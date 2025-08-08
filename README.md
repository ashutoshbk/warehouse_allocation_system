# 🏗️ Warehouse Layout Builder

A one‑page **Streamlit** app that marries your SKU demand file with your warehouse slot bank to generate a ready‑to‑download `warehouse_layout_output.csv`, complete with *Placed / Unplaced / InvalidDemand* status.

---

## ✨ Features

| Step | What happens |
|------|--------------|
| **1. Upload files** | Drag‑and‑drop **`warehouse_layout_input.csv`** (SKU list) and **`available_warehouse_slots.csv`** (slot bank). |
| **2. Generate layout** | Click **Generate layout** once both files are loaded. |
| **3. Review** | View the resulting dataframe in‑app, with badges for *placed / unplaced / invalid* counts. |
| **4. Download** | Grab the auto‑generated **`warehouse_layout_output.csv`** via a one‑click download button. |

---

## 📂 Expected CSV Schemas

### 1. `warehouse_layout_input.csv`
| Column | Type | Notes |
|--------|------|-------|
| `SKU` | string | Unique product ID. |
| `Demand` | string | **High**, **Medium**, or **Low** (case‑insensitive). |
| `Size` | string | Any categorical size label (not used in zoning logic). |

### 2. `available_warehouse_slots.csv`
| Column | Type | Notes |
|--------|------|-------|
| `Zone` | int | Zone number (0‑4). |
| `X` | float/int | Horizontal coordinate or bay. |
| `Y` | float/int | Vertical or depth coordinate. |

### 3. Generated `warehouse_layout_output.csv`
Adds four columns:
| Extra Column | Meaning |
|--------------|---------|
| `Zone` | Assigned zone per rules. |
| `X`, `Y` | Coordinates from slot bank. |
| `Status` | Placed / Unplaced / InvalidDemand. |
| `Reason` | Short reason string. |

---

## 🚀 Quickstart

```bash
# 1. Clone the repo
$ git clone https://github.com/your‑org/warehouse‑layout‑builder.git
$ cd warehouse‑layout‑builder

# 2. Create a virtualenv (conda or venv)
$ python -m venv .venv
$ source .venv/bin/activate  # on Windows: .venv\Scripts\activate

# 3. Install dependencies
$ pip install -r requirements.txt

# 4. Run the Streamlit app
$ streamlit run app.py
```

Open the shown local URL in your browser, upload the two CSVs, and you’re done.

---

## 🛠️ Zone‑Allocation Logic (in plain English)

| Demand | Primary Zone(s) | Secondary Zone(s) |
|--------|-----------------|--------------------|
| High   | 0               | – |
| Medium | 1               | 2 |
| Low    | 3               | 4 |

Within a zone the first unused slot row is chosen. If no slot exists in any allowed zone the SKU is marked **Unplaced**.
