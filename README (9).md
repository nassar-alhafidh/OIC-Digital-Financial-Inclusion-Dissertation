# Three Essays on Digital Financial Inclusion in OIC Economies

## Supplementary data and code

This repository documents the dissertation’s checks on indicator coverage, recorded zeros, PCA weights, governance and participation in digital payments. The references below follow the dissertation’s table numbering. The sample comprises 40 economies in 2015–2024 for the index and 37 economies in 2017–2023 for the income estimates.

### Run the verification

Use Python 3.12 in a clean virtual environment. From the repository root, run

~~~sh
python -m pip install -r requirements.txt
python verify.py
~~~

The runner verifies the SHA-256 manifest, works in a temporary copy and stops if any test fails. No data download is required. The statistical tests include three governance specifications with 399 resamples each. To check only file integrity, run `python verify.py --hash-only`. Use the unchanged release files, including their original line endings. The manifest excludes itself.

For the optional eight charts, pass a directory containing Liberation Sans and Liberation Serif, each in Regular and Bold TTF formats, to `python verify.py --figures /path/to/fonts`. The runner saves the PDFs in `rebuilt-figures/`. Individual scripts may write in place, so use a working copy when running them separately.

### Guide to the evidence

| Dissertation location | Evidence and procedure |
|---|---|
| Chapter III, Tables 6–8 and Appendix G, Table 35 | [Printed inputs and weights](source-review/pca/) and [archived scores](source-review/zero-audit/19_scores.csv). [check_pca.py](source-review/pca/check_pca.py) compares two weighting expressions and checks scaling. [fixed_dfi.py](source-review/governance/fixed_dfi.py) independently fits PCA to the six processed indicators. |
| Chapters III and IV, Figures 1, 4 and 7–11 | [Checks and vector plots](source-review/editorial/) use the indicator panel, ranks, channel screen and numeric table extracts. |
| Chapter V, Table 20 | [Additional checks](source-review/cross-checks/) combine the 259 estimation rows with a trade extract keyed by country and year. Available trade observations total 243. |
| Chapter VI, Table 29 and Appendix F, Table 34 | [Global Findex](source-review/findex/README.md) includes all [160 matches and non-matches](source-review/findex/matches.csv), ranks, changes and correlations. |
| Appendix B, Table 30 | [Coverage counts](source-review/OIC17-Coverage-2015-2023.csv) and [annual flags](source-review/cross-checks/coverage_flags.csv) for the 17 other economies. One means a numerical observation is present, including a reported zero. Coverage alone cannot establish the original selection rule. |
| Appendix D, Table 31 and Appendix F, Table 32 | [Zero audit](source-review/zero-audit/) includes the ledger, release comparisons, scenario results, ranks, refits and bootstrap summaries. The release checks reconcile recorded zeros and reported results. The original zero-treatment scenarios are provided as archived results. |
| Appendix D, governance and Appendix F, Table 33 | [Governance notes](source-review/governance/README.md), [matched observations](source-review/governance/governance_comparison.csv) and [sensitivity results](source-review/governance/wgi_model_results.csv). The 333 comparison records include 74 observations before the estimation window. |

### Data sources and boundaries

- [Essay I](https://doi.org/10.1007/978-3-032-42261-3_25), [Essay II](https://doi.org/10.3390/ijfs14070190) and [Essay III](https://doi.org/10.3390/economies14100488) provide the published methods and tables. [Essay III data, revision 88cb806](https://github.com/Ellbanker/OIC-Economies-Spatial-DFI/tree/88cb806233d68f3b5b4304bd414d1d26ba18dbba) supply the processed indicators, estimation panel and network. The trade extract retains the original missing observations.
- [IMF Financial Access Survey snapshot](https://git.nomics.world/dbnomics-json-data/imf-json-data/-/blob/e62283776241f929b81965c2bfc526668266ebca/FAS/series.jsonl) and [World Development Indicators, March 2025](https://databank.worldbank.org/data/download/Archive/WDI_excel_2025_03_25.zip) support the coverage check. The ITU internet-use indicator is IT.NET.USER.ZS as disseminated by the World Bank. The five FAS series are FCAA_NUM, FCMORA_NUM, FCMAAA_NUM, FCMTA_NUM and FCMTVG_GDP_PT. [Source versions](source-review/zero-audit/source_versions.csv) identify additional data requests. These comparisons cannot reconstruct each original imputation decision.
- The [governance guide](source-review/governance/README.md) and [Findex guide](source-review/findex/README.md) document the World Bank releases. The public tests use extracts. An exact rerun of the 32,403-key source comparison requires the author’s original WGI workbook as well as the linked archives and the Essay III data. The [digest record](source-review/governance/data_checks.json) distinguishes the workbooks. The optional image comparison in `editorial/trace.py` requires Pillow and the original 800 × 400 Essay II raster at `assets/essay2/fig3.jpeg`. It is separate from statistical validation.
- The folders `chapters/` and `back/` contain numeric rows only, retained at the paths expected by the original tests. Essay I tables 06, 07, 08 and 11 contain eigenvalues, loadings, weights and correlations. Essay II tables 02, 03 and 04 report channel gaps, visibility and feature importance. Essay III tables 03 and 04 give the common weights and descriptive statistics. Appendix extracts reproduce numeric rows for Tables 32, 33 and 35. The two Findex fragments hold the rows for Tables 29 and 34.
- This release covers dissertation supplements. Article-specific data availability statements and third-party terms continue to apply. Cite each underlying source alongside the version of this supplement used. Record the release identifier or immutable Git commit when citing the repository.
