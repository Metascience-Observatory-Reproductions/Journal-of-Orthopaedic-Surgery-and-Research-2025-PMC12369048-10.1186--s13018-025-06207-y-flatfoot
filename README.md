# Reproducing data in "Prevalence and functional impact of flexible flatfoot in school-aged children: a cross-sectional clinical and postural assessment" with a random number generator

**Summary**

- All **3,912 cells** of the paper's supplementary spreadsheet (`13018_2025_6207_MOESM1_ESM.xlsx`, 326 children × 12 columns) equal the output of one NumPy program seeded once with `np.random.seed(42)`.
- Six numeric columns are `np.random.normal` draws rounded to 2 decimals, BMI is computed from them, four yes/no-type columns are `np.random.choice` draws, and the flatfoot label is a shuffled list of 98 "Flatfoot" and 228 "No Flatfoot".
- Every mean, SD and proportion in the program is a number printed in the paper's Table 1 or Table 3 (e.g. age 8.52 ± 1.74, 51.53 % male, flatfoot FPI-6 6.02 ± 1.11).
- The paper presents the values as a clinical examination of 326 children and says the dataset was "generated and analyzed during the current study"; it does not mention simulation.
- The sheet's own counts and statistics differ from the tables (173 males against 168), 27 ages fall outside the 6–12 inclusion range, and 57 of 98 "Flatfoot" children have an FPI-6 of 6 or less, below the diagnostic threshold.

## Paper

Saleh M. Kardm, Ziad Ahmed Alanazi, Tariq Abdullah S. Aldugman, Ravi Shankar Reddy, Ajay Prashad Gautam. "Prevalence and functional impact of flexible flatfoot in school-aged children: a cross-sectional clinical and postural assessment". *Journal of Orthopaedic Surgery and Research* 20, article 783 (2025).
DOI: [10.1186/s13018-025-06207-y](https://doi.org/10.1186/s13018-025-06207-y) · Europe PMC: [PMC12369048](https://europepmc.org/article/PMC/PMC12369048)

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

The only supplementary file is `13018_2025_6207_MOESM1_ESM.xlsx` (Sheet1, 326 rows, 12 columns). `flexible_flatfoot_raw_data.csv` is its transcription (`sheet_row` = spreadsheet row). The numeric cells hold values with 2 decimals; the sheet displays them with one.

What the paper says about the data:

- Data availability: "The dataset generated and analyzed during the current study is publicly available on Zenodo at 10.5281/zenodo.15152588."
- Methods (Abstract): "A cross-sectional clinical study was conducted among 326 school-aged children."
- Participants: "The participants included in this study were school-aged children between 6 and 12 years". The diagnostic criteria included "an FPI-6 score of greater than + 6".
- Measurement of BMI: "Weight was measured using a calibrated digital scale, and height was recorded with a wall-mounted stadiometer."
- Statistical analysis: "All statistical analyses were performed using IBM SPSS Statistics version 26.0."

## Finding

```python
import numpy as np

N = 326
np.random.seed(42)                                                    # seeded once
age = np.round(np.random.normal(8.52, 1.74, N), 2)                    # Table 1: 8.52 ± 1.74
gender = np.random.choice(["Male", "Female"], N, p=[0.5153, 0.4847])  # 51.53% / 48.47%
height = np.round(np.random.normal(130.45, 9.26, N), 2)               # 130.45 ± 9.26
weight = np.round(np.random.normal(31.72, 6.45, N), 2)                # 31.72 ± 6.45
bmi = np.round(weight / (height / 100) ** 2, 2)                       # from the rounded values
residence = np.random.choice(["Urban", "Rural"], N, p=[0.5399, 0.4601])   # 53.99% / 46.01%
family_history = np.random.choice(["Yes", "No"], N, p=[0.1871, 0.8129])   # 18.71%
sedentary = np.random.choice(["Yes", "No"], N, p=[0.2209, 0.7791])        # 22.09%
flatfoot = np.array(["Flatfoot"] * 98 + ["No Flatfoot"] * 228)        # 98 (30.06%)
np.random.shuffle(flatfoot)
ff = flatfoot == "Flatfoot"
# Table 3: flatfoot (n = 98) vs no flatfoot (n = 228); one draw per child
paq_c = np.round(np.random.normal(np.where(ff, 2.53, 3.05), np.where(ff, 0.54, 0.61)), 2)
vas = np.round(np.random.normal(np.where(ff, 4.12, 2.91), np.where(ff, 1.03, 0.89)), 2)
fpi6 = np.round(np.random.normal(np.where(ff, 6.02, 3.34), np.where(ff, 1.11, 0.97)), 2)

for name, column in [("Age", age), ("Gender", gender), ("Height_cm", height), ("Weight_kg", weight),
                     ("BMI", bmi), ("Residence", residence), ("Flexible_Flatfoot", flatfoot),
                     ("FPI6_Score", fpi6), ("VAS_Pain_Score", vas), ("PAQ_C_Score", paq_c),
                     ("Family_History_Flatfoot", family_history), ("Sedentary_Lifestyle", sedentary)]:
    print(name, column.tolist())
```

- **Numeric columns.** Age, height, weight, FPI-6, VAS and PAQ-C are normal draws rounded to 2 decimals. Their means and SDs are Table 1's "Mean ± SD" for age, height and weight, and Table 3's group "Mean ± SD" for PAQ-C, VAS and FPI-6. No value is clipped: ages run from 2.88 to 15.22.
- **BMI** is weight / height² from the *rounded* height and weight, rounded to 2 decimals. That reproduces all 326 values; the unrounded draws give 265 of 326 (`replay.py` prints both).
- **Categorical columns.** The probabilities of the four `choice` calls are Table 1's percentages (51.53 %, 53.99 %, 18.71 %, 22.09 %, and their complements). The flatfoot label is not drawn per child: a list with exactly Table 1's 98 cases is shuffled, so the sheet has exactly 98.
- **Group-dependent scores.** PAQ-C, VAS and FPI-6 take one normal draw per child, with the mean and SD of that child's group (vector arguments to `np.random.normal`). They are drawn in the order of Table 3's rows (PAQ-C, VAS, FPI-6), not in the sheet's column order.
- **One stream.** The twelve columns use consecutive parts of the stream after one seeding, with no gaps.
- The paper does not say the values were simulated or generated by a program.

Run `python replay.py`. It writes `compare.csv` and ends with `3912 of 3912 published cells reproduced exactly (12 columns x 326 rows).`

## Published vs generated values

Ten of the 12 columns, first and last three children (generated values rounded to 2 decimals); `Family_History_Flatfoot` and `Sedentary_Lifestyle` and all 326 rows, with unrounded generated values and differences, are in `compare.csv`.

<table>
<tr><th rowspan="2">sheet row</th><th colspan="2">Age</th><th colspan="2">Gender</th><th colspan="2">Height_cm</th><th colspan="2">Weight_kg</th><th colspan="2">BMI</th><th colspan="2">Residence</th><th colspan="2">Flexible_Flatfoot</th><th colspan="2">FPI6_Score</th><th colspan="2">VAS_Pain_Score</th><th colspan="2">PAQ_C_Score</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>2</td><td>9.38</td><td>9.38</td><td>Female</td><td>Female</td><td>133.48</td><td>133.48</td><td>39.50</td><td>39.50</td><td>22.17</td><td>22.17</td><td>Urban</td><td>Urban</td><td>No Flatfoot</td><td>No Flatfoot</td><td>1.36</td><td>1.36</td><td>2.71</td><td>2.71</td><td>3.03</td><td>3.03</td></tr>
<tr><td>3</td><td>8.28</td><td>8.28</td><td>Female</td><td>Female</td><td>128.42</td><td>128.42</td><td>26.45</td><td>26.45</td><td>16.04</td><td>16.04</td><td>Urban</td><td>Urban</td><td>Flatfoot</td><td>Flatfoot</td><td>7.05</td><td>7.05</td><td>1.64</td><td>1.64</td><td>3.76</td><td>3.76</td></tr>
<tr><td>4</td><td>9.65</td><td>9.65</td><td>Female</td><td>Female</td><td>138.13</td><td>138.13</td><td>34.10</td><td>34.10</td><td>17.87</td><td>17.87</td><td>Urban</td><td>Urban</td><td>No Flatfoot</td><td>No Flatfoot</td><td>2.67</td><td>2.67</td><td>4.33</td><td>4.33</td><td>3.38</td><td>3.38</td></tr>
<tr><td colspan="21">320 more rows in compare.csv</td></tr>
<tr><td>325</td><td>12.16</td><td>12.16</td><td>Male</td><td>Male</td><td>136.46</td><td>136.46</td><td>33.72</td><td>33.72</td><td>18.11</td><td>18.11</td><td>Urban</td><td>Urban</td><td>No Flatfoot</td><td>No Flatfoot</td><td>3.67</td><td>3.67</td><td>2.74</td><td>2.74</td><td>1.93</td><td>1.93</td></tr>
<tr><td>326</td><td>6.77</td><td>6.77</td><td>Female</td><td>Female</td><td>128.90</td><td>128.90</td><td>35.81</td><td>35.81</td><td>21.55</td><td>21.55</td><td>Urban</td><td>Urban</td><td>No Flatfoot</td><td>No Flatfoot</td><td>2.33</td><td>2.33</td><td>4.14</td><td>4.14</td><td>4.02</td><td>4.02</td></tr>
<tr><td>327</td><td>6.41</td><td>6.41</td><td>Male</td><td>Male</td><td>131.81</td><td>131.81</td><td>34.39</td><td>34.39</td><td>19.79</td><td>19.79</td><td>Rural</td><td>Rural</td><td>No Flatfoot</td><td>No Flatfoot</td><td>1.66</td><td>1.66</td><td>4.58</td><td>4.58</td><td>2.66</td><td>2.66</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Table 1 prints the generator's parameters, not the sheet's statistics.** Table 1: age 8.52 ± 1.74, height 130.45 ± 9.26, weight 31.72 ± 6.45. The sheet: 8.54 ± 1.69, 131.17 ± 9.14, 32.31 ± 6.47.
2. **Table 1's counts are not the sheet's counts.** Table 1: 168 male, 176 urban, 61 family history, 72 sedentary. The sheet: 173, 173, 62, 71. Each Table 1 count divided by 326 is the probability passed to `choice` (168/326 = 0.5153). Only the flatfoot count (98) agrees, because it was fixed before shuffling.
3. **Table 1's whole-sample FPI-6, VAS, PAQ-C and BMI differ from the sheet.** FPI-6 5.42 ± 1.38 against 4.09 ± 1.49; VAS 3.68 ± 1.21 against 3.37 ± 1.04; PAQ-C 2.74 ± 0.59 against 2.92 ± 0.67; BMI 18.62 ± 2.93 against 19.04 ± 4.64.
4. **Table 2 differs from the sheet.** Flatfoot cases: Table 2 gives 56 males, 32 with a family history and 58 urban; the sheet has 52, 17 and 52. The prevalence CI (25.08–35.04 %) follows from 98 of 326.
5. **BMI does not differ between the groups in the sheet.** Table 3 gives 19.44 ± 3.02 against 18.29 ± 2.76 with p < 0.001; the sheet gives 19.03 ± 5.27 against 19.05 ± 4.36, p = 0.971. Height and weight are drawn independently of the label.
6. **Table 4 is not reproduced by the sheet.** For VAS on FPI-6, BMI and age the paper gives β = +0.41, +0.26, −0.08 and adjusted R² 0.31; the sheet gives +0.253, +0.001, −0.103 and 0.157 (age p = 0.0011; paper 0.097). For PAQ-C the paper gives −0.32, −0.21, +0.04 and R² 0.26; the sheet gives −0.125, −0.003, +0.002 and 0.069. In the sheet BMI correlates with none of FPI-6, VAS, PAQ-C (|r| ≤ 0.058).
7. **27 ages are outside the inclusion range of 6–12 years** (18 below 6, 9 above 12; range 2.88–15.22).
8. **57 of the 98 "Flatfoot" children have an FPI-6 of 6 or less**, although "A total FPI-6 score greater than + 6 was used to define the presence of flexible flatfoot". No "No Flatfoot" child has an FPI-6 above 6.
9. **No FPI-6 value is a whole number** (0 of 326), although the index is the sum of six criteria "scored on a scale from − 2 to + 2".
10. **BMI ranges from 7.34 to 33.38 kg/m²**; 17 children have a BMI below 12.

## Not explained

- **Table 1 variables absent from the sheet:** unilateral/bilateral flatfoot (23 / 75), overweight (84) and obese (38) cannot be compared.
- **The tables' other numbers.** Table 1's FPI-6, VAS, PAQ-C and BMI, Table 2, Table 3's BMI and Table 4 do not follow from the sheet (observations 3–6); how they were obtained is not known.

## Open checks

- The Zenodo record 10.5281/zenodo.15152588 was not downloaded here; its file has not been compared with the supplement.
- Figures 1–3 (group comparison, correlations, regression) were not compared with the sheet.
- No earlier version of the study (thesis, preprint, conference abstract) was searched for.
- The Funding section gives grant "RGP.2/336/46"; the article's funding metadata lists award "RGP.2/22/46". Which is correct was not checked.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-12-10).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.

This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## Related reproductions

Papers sharing authors (all name King Khalid University), each with its own reproduction repository of a separate generator match. The first, by the same five authors, is also a pediatric dataset reproduced from `np.random.seed(42)` with Table 1's parameters.

- [`Frontiers-in-Public-Health-2026-PMC13006610-10.3389--fpubh.2026.1689311-pediatric-pain-predictors`](https://github.com/Metascience-Observatory-Reproductions/Frontiers-in-Public-Health-2026-PMC13006610-10.3389--fpubh.2026.1689311-pediatric-pain-predictors): Kardm et al. (2026), *Frontiers in Public Health*, doi:10.3389/fpubh.2026.1689311. Shared: Saleh M. Kardm, Ziad Ahmed Alanazi, Tariq Abdullah S. Aldugman, Ravi Shankar Reddy, Ajay Prashad Gautam.
- [`Front-Aging-Neurosci-2025-PMC12230001-10.3389--fnagi.2025.1615399-t2dm-proprioception-sway`](https://github.com/Metascience-Observatory-Reproductions/Front-Aging-Neurosci-2025-PMC12230001-10.3389--fnagi.2025.1615399-t2dm-proprioception-sway): Kardm et al. (2025), *Frontiers in Aging Neuroscience*, doi:10.3389/fnagi.2025.1615399. Shared: Saleh M. Kardm, Ziad Ahmed Alanazi, Ravi Shankar Reddy.
- [`Frontiers-in-Bioengineering-and-Biotechnology-2026-PMC13212489-10.3389--fbioe.2026.1762965-hop-tests`](https://github.com/Metascience-Observatory-Reproductions/Frontiers-in-Bioengineering-and-Biotechnology-2026-PMC13212489-10.3389--fbioe.2026.1762965-hop-tests): Alhefzi et al. (2026), *Frontiers in Bioengineering and Biotechnology*, doi:10.3389/fbioe.2026.1762965. Shared: Saleh M. Kardm, Ravi Shankar Reddy, Ajay Prashad Gautam.
- [`Frontiers-in-Psychiatry-2025-PMC12170642-10.3389--fpsyt.2025.1610894-falls-balance-cognition`](https://github.com/Metascience-Observatory-Reproductions/Frontiers-in-Psychiatry-2025-PMC12170642-10.3389--fpsyt.2025.1610894-falls-balance-cognition): Alkhamis et al. (2025), *Frontiers in Psychiatry*, doi:10.3389/fpsyt.2025.1610894. Shared: Saleh M. Kardm, Ravi Shankar Reddy.
- [`J-Orthop-Surg-Res-2025-PMC12254988-10.1186--s13018-025-06054-x-acl-physical-therapy`](https://github.com/Metascience-Observatory-Reproductions/J-Orthop-Surg-Res-2025-PMC12254988-10.1186--s13018-025-06054-x-acl-physical-therapy): Alqahtani et al. (2025), *Journal of Orthopaedic Surgery and Research*, doi:10.1186/s13018-025-06054-x. Shared: Saleh M. Kardm, Ravi Shankar Reddy.
- [`Frontiers-in-Medicine-2026-PMC13079371-10.3389--fmed.2026.1743180-rotator-cuff-physical-therapy`](https://github.com/Metascience-Observatory-Reproductions/Frontiers-in-Medicine-2026-PMC13079371-10.3389--fmed.2026.1743180-rotator-cuff-physical-therapy): Raizah et al. (2026), *Frontiers in Medicine*, doi:10.3389/fmed.2026.1743180. Shared: Saleh M. Kardm, Ravi Shankar Reddy.
- Shared author Ravi Shankar Reddy only:
  - [`Frontiers-in-Public-Health-2024-PMC11416960-10.3389--fpubh.2024.1415882-physiotherapy-older-adults`](https://github.com/Metascience-Observatory-Reproductions/Frontiers-in-Public-Health-2024-PMC11416960-10.3389--fpubh.2024.1415882-physiotherapy-older-adults): Reddy et al. (2024), *Frontiers in Public Health*, doi:10.3389/fpubh.2024.1415882.
  - [`PLOS-One-2024-PMC10871501-10.1371--journal.pone.0298625-hip-oa-raw-data`](https://github.com/Metascience-Observatory-Reproductions/PLOS-One-2024-PMC10871501-10.1371--journal.pone.0298625-hip-oa-raw-data): Alkhamis et al. (2024), *PLOS ONE*, doi:10.1371/journal.pone.0298625.
  - [`PeerJ-2024-PMC11212628-10.7717--peerj.17630-shoulder-strength-t2dm`](https://github.com/Metascience-Observatory-Reproductions/PeerJ-2024-PMC11212628-10.7717--peerj.17630-shoulder-strength-t2dm): Reddy et al. (2024), *PeerJ*, doi:10.7717/peerj.17630.
  - [`Front-Bioeng-Biotechnol-2025-PMC12457825-10.3389--fbioe.2025.1622679-fibromyalgia-proprioception`](https://github.com/Metascience-Observatory-Reproductions/Front-Bioeng-Biotechnol-2025-PMC12457825-10.3389--fbioe.2025.1622679-fibromyalgia-proprioception): Kandakurti et al. (2025), *Frontiers in Bioengineering and Biotechnology*, doi:10.3389/fbioe.2025.1622679.
  - [`Frontiers-in-Aging-Neuroscience-2025-PMC12580282-10.3389--fnagi.2025.1656854-pain-balance-aging`](https://github.com/Metascience-Observatory-Reproductions/Frontiers-in-Aging-Neuroscience-2025-PMC12580282-10.3389--fnagi.2025.1656854-pain-balance-aging): Alshahrani et al. (2025), *Frontiers in Aging Neuroscience*, doi:10.3389/fnagi.2025.1656854.
  - [`Frontiers-in-Neurology-2025-PMC12133549-10.3389--fneur.2025.1601778-tdcs-parkinsonism`](https://github.com/Metascience-Observatory-Reproductions/Frontiers-in-Neurology-2025-PMC12133549-10.3389--fneur.2025.1601778-tdcs-parkinsonism): Reddy et al. (2025), *Frontiers in Neurology*, doi:10.3389/fneur.2025.1601778.
  - [`Frontiers-in-Pediatrics-2025-PMC12198138-10.3389--fped.2025.1595125-scoliosis-balance`](https://github.com/Metascience-Observatory-Reproductions/Frontiers-in-Pediatrics-2025-PMC12198138-10.3389--fped.2025.1595125-scoliosis-balance): Koura et al. (2025), *Frontiers in Pediatrics*, doi:10.3389/fped.2025.1595125.
  - [`Frontiers-in-Public-Health-2025-PMC11782224-10.3389--fpubh.2025.1497079-clbp-posture-demographics`](https://github.com/Metascience-Observatory-Reproductions/Frontiers-in-Public-Health-2025-PMC11782224-10.3389--fpubh.2025.1497079-clbp-posture-demographics): Alshahrani et al. (2025), *Frontiers in Public Health*, doi:10.3389/fpubh.2025.1497079.
  - [`J-Orthop-Surg-Res-2025-PMC11829552-10.1186--s13018-025-05572-y-ra-cervical-proprioception`](https://github.com/Metascience-Observatory-Reproductions/J-Orthop-Surg-Res-2025-PMC11829552-10.1186--s13018-025-05572-y-ra-cervical-proprioception): Alkhamis et al. (2025), *Journal of Orthopaedic Surgery and Research*, doi:10.1186/s13018-025-05572-y.
  - [`J-Orthop-Surg-Res-2025-PMC11907991-10.1186--s13018-025-05683-6-hypermobility-lumbar-proprioception`](https://github.com/Metascience-Observatory-Reproductions/J-Orthop-Surg-Res-2025-PMC11907991-10.1186--s13018-025-05683-6-hypermobility-lumbar-proprioception): ALMohiza et al. (2025), *Journal of Orthopaedic Surgery and Research*, doi:10.1186/s13018-025-05683-6.
  - [`PLOS-One-2025-PMC12161550-10.1371--journal.pone.0323457-cervicocephalic-kinesthesia`](https://github.com/Metascience-Observatory-Reproductions/PLOS-One-2025-PMC12161550-10.1371--journal.pone.0323457-cervicocephalic-kinesthesia): Anand et al. (2025), *PLOS One*, doi:10.1371/journal.pone.0323457.
  - [`PeerJ-2025-PMC12721122-10.7717--peerj.20372-core-endurance-low-back-pain`](https://github.com/Metascience-Observatory-Reproductions/PeerJ-2025-PMC12721122-10.7717--peerj.20372-core-endurance-low-back-pain): Reddy et al. (2025), *PeerJ*, doi:10.7717/peerj.20372.
  - [`Frontiers-in-Medicine-2026-PMC13050852-10.3389--fmed.2026.1772639-knee-oa-falls-performance`](https://github.com/Metascience-Observatory-Reproductions/Frontiers-in-Medicine-2026-PMC13050852-10.3389--fmed.2026.1772639-knee-oa-falls-performance): Alkhamis et al. (2026), *Frontiers in Medicine*, doi:10.3389/fmed.2026.1772639.
  - [`Frontiers-in-Medicine-2026-PMC13066311-10.3389--fmed.2026.1760680-tka-asymmetry-raw-data`](https://github.com/Metascience-Observatory-Reproductions/Frontiers-in-Medicine-2026-PMC13066311-10.3389--fmed.2026.1760680-tka-asymmetry-raw-data): Koura et al. (2026), *Frontiers in Medicine*, doi:10.3389/fmed.2026.1760680.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as data or results exactly from a standard random-number generator with a well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every cell it reports as reproduced equals the published value, and any published cell that does not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does not show how they got there. There can be innocent explanations, such as a placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the paper says about the values and what is still unexplained.

## Technical notes

- The stream is NumPy's legacy `RandomState` (MT19937). `normal` uses the polar method (uniforms in pairs, second normal cached); `choice` with `p` uses one uniform per child; `shuffle` uses 325 bounded integer draws. 326 normals leave no cached value.
- The screen matched three blocks (age, height, weight) and counted stream positions as standard normals from the seed: age 0–325, height 572–897, weight 898–1,223. The 326 gender uniforms take the place of normal positions 326–571. The kit does not cover the later blocks; `replay.py` draws them in sequence.
- `compare.csv`: `BMI_generated` is the unrounded ratio of the rounded height and weight; categorical cells have an empty `_diff`; whole-number cells are stored as `3` or `143` and compared as numbers.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 13018_2025_6207_MOESM1_ESM.xlsx [Sheet1], column 'Age' | `np.random.seed(42)`, then `np.random.normal(8.52, 1.74, 326)` | — | 0–325 | 326 of 326 |
| F1B2 | 13018_2025_6207_MOESM1_ESM.xlsx [Sheet1], column 'Height_cm' | `np.random.seed(42)`, then `np.random.normal(130.45, 9.26, 898)` | — | 572–897 | 326 of 326 |
| F1B3 | 13018_2025_6207_MOESM1_ESM.xlsx [Sheet1], column 'Weight_kg' | `np.random.seed(42)`, then `np.random.normal(31.72, 6.45, 1224)` | — | 898–1223 | 326 of 326 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `flexible_flatfoot_raw_data.csv` | transcription of `13018_2025_6207_MOESM1_ESM.xlsx` [Sheet1], 326 rows, the sheet's column names, plus `sheet_row` |
| `replay.py` | regenerates all 3,912 cells with NumPy only, writes `compare.csv`, exits non-zero on any mismatch |
| `compare.csv` | published, generated (unrounded) and difference for every cell, one triplet per column |
| `checks.py` | the supporting observations above (NumPy and SciPy) |
| `requirements.txt` | `numpy`, `scipy` |
| `sources/` | the supplementary workbook, kept locally (not committed) |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "This research was funded by the Deanship of Research and Graduate Studies at King Khalid University, Saudi Arabia, under a Large Research Project grant (Grant No. RGP.2/336/46)."
