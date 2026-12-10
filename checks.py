"""Consistency checks between the supplementary dataset and the paper's own text and tables
(no random-number generator needed).

Run:  python checks.py      (numpy and scipy)
"""

import csv
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "flexible_flatfoot_raw_data.csv", encoding="utf-8")))
n = len(rows)


def num(c, sel=None):
    return np.array([float(r[c]) for r in rows if sel is None or sel(r)])


def count(c, v, sel=None):
    return sum(r[c] == v for r in rows if sel is None or sel(r))


FF = lambda r: r["Flexible_Flatfoot"] == "Flatfoot"          # noqa: E731
NO = lambda r: r["Flexible_Flatfoot"] == "No Flatfoot"       # noqa: E731
ms = lambda x: f"{x.mean():.2f} ± {x.std(ddof=1):.2f}"       # noqa: E731

print(f"1. Table 1 (n = 326) vs the sheet (n = {n})")
for label, col, paper in [("Age (years)", "Age", "8.52 ± 1.74"), ("Height (cm)", "Height_cm", "130.45 ± 9.26"),
                          ("Weight (kg)", "Weight_kg", "31.72 ± 6.45"), ("BMI", "BMI", "18.62 ± 2.93"),
                          ("FPI-6", "FPI6_Score", "5.42 ± 1.38"), ("VAS", "VAS_Pain_Score", "3.68 ± 1.21"),
                          ("PAQ-C", "PAQ_C_Score", "2.74 ± 0.59")]:
    print(f"   {label:<14} Table 1 {paper:<15} sheet {ms(num(col))}")
for label, col, v, paper in [("Male", "Gender", "Male", 168), ("Urban", "Residence", "Urban", 176),
                             ("Flatfoot", "Flexible_Flatfoot", "Flatfoot", 98),
                             ("Family history", "Family_History_Flatfoot", "Yes", 61),
                             ("Sedentary", "Sedentary_Lifestyle", "Yes", 72)]:
    print(f"   {label:<14} Table 1 {paper} ({100 * paper / n:.2f}%, p = {paper / n:.4f})   sheet {count(col, v)}")

print("\n2. Table 3 (by group) vs the sheet; independent-samples t-test on the sheet")
for label, col, a, b in [("PAQ-C", "PAQ_C_Score", "2.53 ± 0.54", "3.05 ± 0.61"),
                         ("VAS", "VAS_Pain_Score", "4.12 ± 1.03", "2.91 ± 0.89"),
                         ("FPI-6", "FPI6_Score", "6.02 ± 1.11", "3.34 ± 0.97"),
                         ("BMI", "BMI", "19.44 ± 3.02", "18.29 ± 2.76")]:
    x, y = num(col, FF), num(col, NO)
    print(f"   {label:<6} flatfoot: Table 3 {a}, sheet {ms(x)} | no flatfoot: Table 3 {b}, sheet {ms(y)} | "
          f"paper p < 0.001, sheet p = {stats.ttest_ind(x, y).pvalue:.3g}")

print("\n3. Table 2 (flatfoot cases, n = 98) vs the sheet")
print(f"   age {ms(num('Age', FF))} (Table 2: 8.34 ± 1.69); BMI {ms(num('BMI', FF))} (19.44 ± 3.02)")
print(f"   male {count('Gender', 'Male', FF)} (56), family history {count('Family_History_Flatfoot', 'Yes', FF)} (32), "
      f"urban {count('Residence', 'Urban', FF)} (58)")
p = 98 / n
half = 1.96 * np.sqrt(p * (1 - p) / n)
print(f"   prevalence {100 * p:.2f}%, Wald 95% CI {100 * (p - half):.2f}-{100 * (p + half):.2f}% (paper: 25.08-35.04%)")

print("\n4. Inclusion criterion 'aged 6-12 years'")
age = num("Age")
print(f"   ages {age.min():.2f}-{age.max():.2f}; below 6: {(age < 6).sum()}, above 12: {(age > 12).sum()}, "
      f"outside 6-12: {((age < 6) | (age > 12)).sum()}")

print("\n5. Diagnostic rule 'FPI-6 score greater than + 6'")
f_ff, f_no = num("FPI6_Score", FF), num("FPI6_Score", NO)
print(f"   'Flatfoot' rows with FPI-6 <= 6: {(f_ff <= 6).sum()} of {len(f_ff)}; "
      f"'No Flatfoot' rows with FPI-6 > 6: {(f_no > 6).sum()} of {len(f_no)}")
fpi = num("FPI6_Score")
print(f"   FPI-6 (a sum of six items scored -2..+2) is a whole number in {np.isclose(fpi, np.round(fpi)).sum()} of {n} rows")

print("\n6. Table 4 regressions (paper: beta for FPI-6, BMI, Age; adjusted R^2) vs OLS on the sheet")
X = np.column_stack([np.ones(n), num("FPI6_Score"), num("BMI"), num("Age")])
for label, col, paper in [("VAS", "VAS_Pain_Score", "+0.41, +0.26, -0.08; R2 0.31"),
                          ("PAQ-C", "PAQ_C_Score", "-0.32, -0.21, +0.04; R2 0.26")]:
    y = num(col)
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    r2 = 1 - resid @ resid / ((y - y.mean()) @ (y - y.mean()))
    adj = 1 - (1 - r2) * (n - 1) / (n - X.shape[1])
    se = np.sqrt(np.diag(resid @ resid / (n - X.shape[1]) * np.linalg.inv(X.T @ X)))
    pv = 2 * stats.t.sf(np.abs(beta / se), n - X.shape[1])
    print(f"   {label:<6} paper {paper} | sheet {beta[1]:+.3f}, {beta[2]:+.3f}, {beta[3]:+.3f}; adj R2 {adj:.3f}; "
          f"p = {pv[1]:.2g}, {pv[2]:.2g}, {pv[3]:.2g}")

print("\n7. Correlations of BMI with FPI-6, VAS and PAQ-C on the sheet (paper: weak positive with FPI-6 and pain, weak negative with activity)")
for col in ("FPI6_Score", "VAS_Pain_Score", "PAQ_C_Score"):
    r, pr = stats.pearsonr(num("BMI"), num(col))
    print(f"   BMI vs {col:<15} r = {r:+.3f}, p = {pr:.2f}")

print("\n8. BMI range in the sheet")
bmi = num("BMI")
print(f"   {bmi.min():.2f}-{bmi.max():.2f} kg/m2; below 12: {(bmi < 12).sum()}, above 30: {(bmi > 30).sum()}")
