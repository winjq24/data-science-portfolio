# Jiaqi (Yuki) Xiong · Data science portfolio

I study statistics at The Chinese University of Hong Kong. My interests include statistical modeling, experimental design, and how model results inform product decisions.

## Start here

| Project | Code | Data used by the public example |
| --- | --- | --- |
| Portfolio allocation and rolling backtest | [Python script](portfolio_backtest.py) · [Introductory notebook](portfolio_allocation_demo.ipynb) | Simulated asset returns |
| Burglary complaint count modeling | [R panel analysis](burglary_panel_analysis.R) · [Introductory script](burglary_count_demo.R) | Simulated monthly counts |
| Sydney Airbnb pricing and listing-photo colour | [Team project notes and Python example](AIRBNB.md) | Simulated listings by default, or a supplied CSV |
| Hong Kong air quality | [Python script](aqhi_station_comparison.py) · [Results and input format](PROJECTS.md#hong-kong-aqhi-station-comparison) | Requires the prepared March 2023 course CSV, which is not bundled |

The [project guide](PROJECTS.md) lists dependencies and run commands. The public examples demonstrate selected methods. Their outputs are separate from the original team-project results below.

## Original STAT4011 team projects

**New York City burglary complaints.** I led the team, built a panel of 57,456 monthly precinct-area-by-premises observations covering 2017–2025, and fit Poisson and negative binomial regressions. The Pearson dispersion statistics were 2.55 and 1.13, respectively. We also compared precinct-clustered and monthly HAC confidence intervals.

**Systematic equity portfolio construction.** I compared seven expected-return estimators in our S&P 500 team project. The estimates showed weak predictive signal, so we compared risk-based allocations in a historical backtest. We selected risk parity after weighing returns, drawdowns, and concentration.

**Languages and tools:** Python, R, SQL
