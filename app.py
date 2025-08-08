import streamlit as st
import pandas as pd
from io import BytesIO
from pathlib import Path

st.set_page_config(page_title="Warehouse Layout Builder", layout="wide")

st.title("📦 Warehouse Layout Builder")

st.markdown(
    "Upload your **SKU list** and **slot bank** CSVs, then click **Generate layout**. "
    "You'll get an on‑screen preview and a downloadable `warehouse_layout_output.csv`."
)

# ----------------------------------------------------------------------------------
# 1. File upload widgets
# ----------------------------------------------------------------------------------
sku_file = st.file_uploader("SKU list → `warehouse_layout_input.csv`", type=["csv"], key="sku")
slot_file = st.file_uploader("Slot bank → `available_warehouse_slots.csv`", type=["csv"], key="slots")

# Disable the action button until both files are provided
btn_disabled = not (sku_file and slot_file)

generate_btn = st.button("Generate layout", disabled=btn_disabled, use_container_width=True)

# Fixed zone‑mapping constants
ZONE_RULES: dict[str, list[int]] = {
    "high":   [0],
    "medium": [1, 2],
    "low":    [3, 4],
}

# ----------------------------------------------------------------------------------
# Helper functions
# ----------------------------------------------------------------------------------

def normalise_demand_label(label: str) -> str | None:
    """Return 'high', 'medium', or 'low'; None if the value is invalid."""
    key = str(label).strip().lower()
    return key if key in ZONE_RULES else None


def allocate_slots(skus: pd.DataFrame, slots: pd.DataFrame) -> pd.DataFrame:
    """Core allocation logic. Returns the layout dataframe."""
    slots = slots.copy()
    slots["used"] = False

    out = skus.copy()
    out["Zone"] = pd.NA
    out["X"] = pd.NA
    out["Y"] = pd.NA
    out["Status"] = pd.NA
    out["Reason"] = pd.NA

    for idx, row in out.iterrows():
        demand_key = normalise_demand_label(row["Demand"])
        if demand_key is None:
            out.at[idx, "Status"] = "InvalidDemand"
            out.at[idx, "Reason"] = "Invalid demand value"
            continue

        placed = False
        for z in ZONE_RULES[demand_key]:
            mask = (~slots["used"]) & (slots["Zone"] == z)
            if mask.any():
                slot_idx = mask.idxmax()
                slot_row = slots.loc[slot_idx]
                slots.at[slot_idx, "used"] = True

                out.at[idx, "Zone"] = int(slot_row["Zone"])
                out.at[idx, "X"] = slot_row["X"]
                out.at[idx, "Y"] = slot_row["Y"]
                out.at[idx, "Status"] = "Placed"
                out.at[idx, "Reason"] = "Slot assigned"
                placed = True
                break

        if not placed:
            out.at[idx, "Status"] = "Unplaced"
            out.at[idx, "Reason"] = "No available slot"

    return out[[
        "SKU", "Demand", "Size", "Zone", "X", "Y", "Status", "Reason"
    ]]


def convert_df_to_csv(df: pd.DataFrame) -> bytes:
    """Utility to convert DataFrame to CSV (UTF‑8) bytes."""
    return df.to_csv(index=False).encode("utf-8")


# ----------------------------------------------------------------------------------
# 2. Main action
# ----------------------------------------------------------------------------------
if generate_btn and sku_file and slot_file:
    try:
        df_skus = pd.read_csv(sku_file, dtype=str)
        df_slots = pd.read_csv(slot_file)
    except Exception as exc:
        st.error(f"❌ Failed to read CSV files — {exc}")
        st.stop()

    # Basic column validation
    required_sku_cols = {"SKU", "Demand", "Size"}
    required_slot_cols = {"Zone", "X", "Y"}

    if not required_sku_cols.issubset(df_skus.columns):
        st.error(f"SKU file missing columns: {sorted(required_sku_cols)}")
        st.stop()

    if not required_slot_cols.issubset(df_slots.columns):
        st.error(f"Slot bank file missing columns: {sorted(required_slot_cols)}")
        st.stop()

    # Perform allocation
    layout_df = allocate_slots(df_skus, df_slots)

    # Summary metrics
    placed_cnt = (layout_df["Status"] == "Placed").sum()
    unplaced_cnt = (layout_df["Status"] == "Unplaced").sum()
    invalid_cnt = (layout_df["Status"] == "InvalidDemand").sum()

    st.success(
        f"✅ Allocation complete — **{placed_cnt} placed · {unplaced_cnt} unplaced · {invalid_cnt} invalid**"
    )

    # Display the dataframe
    st.dataframe(layout_df, use_container_width=True, height=400)

    # Download button
    csv_bytes = convert_df_to_csv(layout_df)
    st.download_button(
        label="📥 Download CSV",
        data=csv_bytes,
        file_name="warehouse_layout_output.csv",
        mime="text/csv",
        use_container_width=True,
    )
