# Global Findex comparison in Chapter VI

This is a thesis-level analysis. The three articles, the scoring rule, the channel screen and the income model are unchanged.

## Inputs

- World Bank, Global Findex Database 2025, [download page](https://www.worldbank.org/en/publication/globalfindex/download-data), accessed 16 December 2026. Source [country CSV](https://thedocs.worldbank.org/en/doc/be6615202d1f08a25855c8ac2d615122-0050012025/related/GlobalFindexDatabase2025.csv) and [glossary](https://thedocs.worldbank.org/en/doc/be6615202d1f08a25855c8ac2d615122-0050012025/related/GlobalFindex2025-glossary.xlsx), sheet Glossary, row 118. See sha256.txt for both input digests. The World Bank is the source of the survey estimates. The ranks and correlations are the researcher's calculations.
- The glossary calls the series g20.any. The CSV column g20_any gives a fraction of adults aged 15+ reporting at least one qualifying digital payment made or received in the past year. The displayed percentage is 100 times this fraction. The two activities can overlap. No component shares are added. Only rows with both group fields set to all are used.
- [Survey design](https://www.worldbank.org/en/publication/globalfindex/methodology) and [2024 coverage](https://thedocs.worldbank.org/en/doc/be6615202d1f08a25855c8ac2d615122-0050012025/related/Survey-methodology.pdf), pp. 267 and 293. [Background on the 2021 and 2022 surveys](https://microdata.worldbank.org/catalog/4607). Dates in the analysis are those of the CSV records.
- The archived DFI scores come from ../zero-audit/19_scores.csv, column archived. All 400 were checked independently in ../governance/fixed_dfi.py. The original 2024 screen is the baseline in ../zero-audit/11_screen_2024.csv. The script joins the 37 economy codes in ../governance/governance_comparison.csv plus AFG, LBY and SDN, using PSE for Palestine. Scores, thresholds and candidates remain fixed.

## Reproduction

Run from this folder in an extracted copy of this repository. Python 3.10 or later suffices for the calculations.

    python compare.py
    python validate.py

To reconstruct the extract from the original file, use the command below before validation. It checks the digest to protect against silently mixing data releases.

    python compare.py /path/to/GlobalFindexDatabase2025.csv

Optional graphics rebuild with ReportLab and Liberation Serif Regular and Bold installed in the supplied directory:

    python plot.py /path/to/font/directory

The chart uses the 2024 matched ranks. The text labels identify the four matched screen cases, the DFI leader and the other economies with absolute gaps greater than ten. A larger gap means that participation ranks higher relative to DFI.

## Files and interpretation

- findex_extract.csv contains 99 country-year rows, including two missing items, selected from the country file. matches.csv covers all 40 economies in each of 2017, 2021, 2022 and 2024. Missing rows and unavailable items are distinguished. The 2022 observations form a timing check only. The 2021 and 2022 sets are disjoint.
- changes.csv records 2024 less 2017 in original units for 30 economies. The script ranks the differences themselves. The common sample is the intersection of the 2017, 2021 and 2024 matches. Each correlation uses new ranks for that sample, with average ranks for ties and equal weight for each economy. The highest value has rank 1.
- correlations.csv contains the Spearman coefficients, including leave-one-economy-out ranges. Those ranges measure sensitivity to composition, not statistical confidence. No population weights are applied across economies. The figures describe aggregate estimates and do not recover users' channels, survey sampling error or individual changes.
- summary.tex and ranks.tex are the numeric rows used in the thesis. The optional plot script writes the chart to assets/synthesis. The validation script independently checks the key results and calculations cited in the manuscript.
