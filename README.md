# Jiaqi (Yuki) Xiong

I study statistics at The Chinese University of Hong Kong. My interests include statistical modeling, experimental design, and how model results inform product decisions.

## Selected projects

### New York City burglary complaint modeling · R

For my STAT4011 final-year project, I led a team studying how burglary complaint counts varied by premises type over time. I built a monthly panel of 57,456 observations covering 2017–2025 and fit Poisson and negative binomial regressions. The Pearson dispersion statistic was 2.55 for the Poisson model and 1.13 for the negative binomial model. We also checked sensitivity to dependence using precinct-clustered and month-HAC intervals.

### Systematic equity portfolio construction · Python

In a team project, I compared seven expected-return estimators for an S&P 500 portfolio. When the return estimates showed weak predictive signal, we compared risk-based allocations using a historical backtest. We selected risk parity after considering returns, drawdowns, and concentration.

**Tools:** Python, R, SQL

## Runnable code samples

Both samples use simulated data.

- [Portfolio allocation notebook](portfolio_allocation_demo.ipynb) — Run all cells in Python with NumPy, pandas, and SciPy. Compares minimum variance, risk parity, and maximum diversification.
- [Burglary count-modeling script](burglary_count_demo.R) — Run `Rscript burglary_count_demo.R` with the MASS package installed. Compares Poisson and negative binomial models using Pearson dispersion.


## Extended analyses

See the [project guide](PROJECTS.md) for the rolling portfolio backtest, time-aware count modeling, and Hong Kong air-quality comparison.


## Sydney Airbnb price prediction

[Team project summary and runnable companion](AIRBNB.md) — A matched comparison of held-out prediction errors with and without listing-photo colour.
