# Governance reconstruction for Essay III

The published estimation panel determines inclusion, in the order of the labelled network matrix. The matching exercise extends the same 37 economies back two years for validation only. A record for 2015 or 2016 has an empty Gov_panel field by design.

## Sources checked on 16 December 2026

- The author-supplied wgidataset_with_sourcedata.xlsx was read without modification. Its internal modification date is 9 December 2025. The archived 2025 workbook records 11 December 2025. Both have 32,403 identical economy, year and dimension keys and identical governance estimates. Other workbook content need not match. Neither timestamp is a download date.
- [World Bank WGI archive](https://www.worldbank.org/en/publication/worldwide-governance-indicators/documentation/previous-dataset). Download the [2025 workbook](https://www.worldbank.org/content/dam/sites/govindicators/doc/wgidataset_with_sourcedata-2025.xlsx) as archive.xlsx and the [2024 workbook](https://www.worldbank.org/content/dam/sites/govindicators/doc/wgidataset-2024.xlsx) as archive24.xlsx. The earlier workbook uses WBG for West Bank and Gaza. Its key maps to PSE in the newer release and Palestine in the study.
- [Essay III data and code, pinned revision](https://github.com/Ellbanker/OIC-Economies-Spatial-DFI/tree/88cb806233d68f3b5b4304bd414d1d26ba18dbba). OIC_Master_Data_with_DFI.xlsx supplies the master comparison. The primary panel and matrix are python/combined_panel_with_trade_income.csv and python/W_primary_2015_2023_available.csv. The six processed DFI indicators come from OIC_Data_Cleaned_Imputed.csv. The model uses the 259 annual observations in the estimation CSV.
- The methods in compare.py, refit.py and fixed_dfi.py are independent implementations for the thesis. They do not execute code from the repository. File hashes and runtime details are in data_checks.json, fixed_dfi.json and run_info.json.

## Repeat the checks

Use Python 3.10 or later with NumPy, SciPy and openpyxl. Run inside this folder on a copy, since the scripts replace the local audit outputs. The checks below use the included extracts and need no internet access.

    python refit.py
    python fixed_dfi.py
    python validate.py

For the full release comparison, retain the supplied workbook separately and use the two World Bank archives and the extracted repository root described above. Run the following before the three commands above, substituting the local paths.

    python compare.py wgidataset_with_sourcedata.xlsx archive.xlsx archive24.xlsx path_to_repository_root

## What the files check

- governance_comparison.csv lists the six estimates, their mean, the composite rounded once, the counterfactual using early rounding, the master and panel observations and the 2024 estimates. Gov_before uses decimal ties away from zero. The stored precision is retained for reproducibility.
- data_checks.json compares the 333 and 259 rows separately. In it, Gov_after, Gov_before, Gov_2025 and Gov_2024 count matches against the master. For the model years, the master and estimation panel agree on all observations.
- rounding_check.csv isolates the rounding convention. The 223 count uses numpy.round on binary floats at both stages. The 225 and 218 counts use decimal ties to even and ties away from zero, respectively. Forty-eight early-rounded means lie on midpoints between hundredths. Totals are sensitive to floating point representation in that counterfactual. The rule with rounding only after aggregation is stable.
- model_inputs.csv is a reduced extract of the estimation data. W_primary_2015_2023_available.csv preserves the supplied row and column labels. refit.py recalculates within and between regressors, holds the network fixed, and includes the same six year indicators, recentered with an intercept. The balanced panel permits the exact split of the random-intercept likelihood into within and between subspaces. The within variance and between variance are profiled separately. The script checks the positive random-intercept variance condition in each fit. Model-based standard errors use the inverse observed information via profile curvature. The spatial outcome coefficient is bounded at ±0.98. The script stops if a fitted coefficient reaches the boundary.
- wgi_model_results.csv contains the estimates, model-based standard errors and two-sided Wald probabilities, and conditional percentile intervals. trajectory_draws.csv records 399 country-trajectory resamples per version with fixed regressors and network. Each series uses the same sequence of resampled country indices. These calculations do not establish causation or eliminate uncertainty about the residual structure.
- fixed_dfi.py uses the published processed indicators to re-estimate PCA, retaining eigenvalues over one. It checks both the 400 archived scores and the DFI regressor actually held fixed across governance runs. It does not assess earlier collection or imputation decisions.

- validate.py uses the companion zero-audit records and the LaTeX table in this project. Keep the project folder structure intact for the checks.
