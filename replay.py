"""Regenerate the supplementary dataset of PMC12369048 from np.random.seed(42) and compare it cell by cell.

Paper: Kardm SM, Alanazi ZA, Aldugman TAS, Reddy RS, Gautam AP. "Prevalence and functional impact of
flexible flatfoot in school-aged children: a cross-sectional clinical and postural assessment."
J Orthop Surg Res 2025; 20: 783. https://doi.org/10.1186/s13018-025-06207-y

The supplementary file 13018_2025_6207_MOESM1_ESM.xlsx (Sheet1, 326 rows, 12 columns) is transcribed in
flexible_flatfoot_raw_data.csv (column sheet_row = spreadsheet row). One seeded NumPy stream produces
all 12 columns, in the order below. Every mean, SD and proportion is printed in the paper's Table 1
(whole sample) or Table 3 (by flatfoot group).

Run:  python replay.py      (numpy only; writes compare.csv; exits non-zero on any mismatch)
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
N = 326

# ============================ the generating recipe ============================
np.random.seed(42)                                                     # seeded once
raw = {}                                                               # exact output before rounding
raw["Age"] = np.random.normal(8.52, 1.74, N)                           # Table 1: 8.52 ± 1.74
raw["Gender"] = np.random.choice(["Male", "Female"], N, p=[0.5153, 0.4847])        # 51.53% / 48.47%
raw["Height_cm"] = np.random.normal(130.45, 9.26, N)                   # 130.45 ± 9.26
raw["Weight_kg"] = np.random.normal(31.72, 6.45, N)                    # 31.72 ± 6.45
h, w = np.round(raw["Height_cm"], 2), np.round(raw["Weight_kg"], 2)
raw["BMI"] = w / (h / 100) ** 2                                        # from the ROUNDED height and weight
raw["Residence"] = np.random.choice(["Urban", "Rural"], N, p=[0.5399, 0.4601])     # 53.99% / 46.01%
raw["Family_History_Flatfoot"] = np.random.choice(["Yes", "No"], N, p=[0.1871, 0.8129])   # 18.71%
raw["Sedentary_Lifestyle"] = np.random.choice(["Yes", "No"], N, p=[0.2209, 0.7791])       # 22.09%
flat = np.array(["Flatfoot"] * 98 + ["No Flatfoot"] * 228)             # Table 1: 98 (30.06%)
np.random.shuffle(flat)
raw["Flexible_Flatfoot"] = flat
ff = flat == "Flatfoot"
# one draw per child; mean and SD depend on the group (Table 3: flatfoot n = 98 vs no flatfoot n = 228)
raw["PAQ_C_Score"] = np.random.normal(np.where(ff, 2.53, 3.05), np.where(ff, 0.54, 0.61))
raw["VAS_Pain_Score"] = np.random.normal(np.where(ff, 4.12, 2.91), np.where(ff, 1.03, 0.89))
raw["FPI6_Score"] = np.random.normal(np.where(ff, 6.02, 3.34), np.where(ff, 1.11, 0.97))

CATEGORICAL = {"Gender", "Residence", "Family_History_Flatfoot", "Sedentary_Lifestyle", "Flexible_Flatfoot"}

# ====================== compare with the published dataset ======================
published = list(csv.DictReader(open(HERE / "flexible_flatfoot_raw_data.csv", encoding="utf-8")))
assert len(published) == N
columns = [c for c in published[0] if c != "sheet_row"]               # the sheet's own column order

out, tally = [], {c: 0 for c in columns}
for i, r in enumerate(published):
    row = {"sheet_row": r["sheet_row"]}
    for c in columns:
        pub = r[c]
        if c in CATEGORICAL:
            gen = str(raw[c][i])
            ok = pub == gen
            row.update({f"{c}_published": pub, f"{c}_generated": gen, f"{c}_diff": ""})
        else:
            g = float(raw[c][i])
            ok = float(pub) == float(f"{g:.2f}")         # the draw rounded to 2 decimals (whole numbers are stored as 3, 143)
            d = float(pub) - g
            row.update({f"{c}_published": pub, f"{c}_generated": repr(g),
                        f"{c}_diff": "0" if d == 0 else f"{d:.2e}"})
        tally[c] += ok
    out.append(row)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    wr = csv.DictWriter(f, list(out[0]))
    wr.writeheader()
    wr.writerows(out)

for c in columns:
    print(f"{c:<24} {tally[c]} of {N}")
alt = (raw["Weight_kg"] / (raw["Height_cm"] / 100) ** 2)   # BMI from the UNROUNDED height and weight
print(f"(BMI from the unrounded height and weight instead: "
      f"{sum(float(r['BMI']) == float(f'{a:.2f}') for r, a in zip(published, alt))} of {N})")
ok, n = sum(tally.values()), N * len(columns)
print(f"\n{ok} of {n} published cells reproduced exactly (12 columns x 326 rows).")
sys.exit(0 if ok == n else 1)
