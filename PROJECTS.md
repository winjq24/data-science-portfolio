# Project guide

These walkthroughs extend the project summaries on the [portfolio home page](README.md). The portfolio and count-modeling extensions use simulated data, and their outputs are separate from the original STAT4011 team-project results.

## Rolling portfolio allocation

Run `python portfolio_backtest.py` with NumPy, pandas, SciPy, and scikit-learn installed. The [backtest](portfolio_backtest.py) compares minimum variance, risk parity, and maximum diversification against equal weighting. The three optimization rules estimate covariance using only the prior 252 simulated trading days. All four strategies rebalance every 21 trading days. It compares sample and Ledoit–Wolf covariance, allows weights to drift between rebalances, and charges 10 basis points per unit of turnover and applies the same cost rate to the initial deployment. It reports annualized return, annualized volatility, drawdown, concentration, and turnover.

## Complaint counts and time-aware diagnostics

Run `Rscript burglary_panel_analysis.R` with MASS and sandwich installed. The [analysis](burglary_panel_analysis.R) builds a simulated monthly precinct-by-premises panel, compares Poisson and negative binomial regressions, and evaluates both on the last 12 months. It reports holdout MAE and compares model-based, precinct-clustered, and monthly HAC intervals for the interaction in the negative binomial model. These estimates describe an association in the simulation.

## Hong Kong AQHI station comparison

The [AQHI script](aqhi_station_comparison.py) reads a prepared March 2023 class-project extract with columns `Date, Hour, AQHI, Places`. Run `python aqhi_station_comparison.py path/to/extract.csv` with pandas. The CSV uses dates in YYYY/M/D format, hours labeled 1–24, and the station labels Mongkok and Shatin. The original project identified the Hong Kong Environmental Protection Department AQHI archive as its source.

On the local extract, the script aligned 744 hourly pairs across 31 dates. Mean AQHI was 4.476 at Mongkok and 3.899 at Shatin, a difference of 0.577. These are descriptive summaries of the course extract for one month. The prepared course CSV is external to this repository.

## Sydney Airbnb price prediction

See the [team project notes and run instructions](AIRBNB.md) for a comparison of held-out price prediction errors with and without listing-photo colour.
