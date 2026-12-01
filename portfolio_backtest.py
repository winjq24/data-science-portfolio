"""Rolling portfolio allocation on simulated returns from a STAT4011 project extension."""
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from sklearn.covariance import LedoitWolf

TRADING_DAYS = 252
LOOKBACK = 252
REBALANCE = 21
COST_PER_TURNOVER = 0.001


def market_returns():
    rng = np.random.default_rng(4011)
    n_days, n_assets = 1260, 8
    volatility = np.where(np.arange(n_days) < 700, 0.008, 0.017)
    factor = rng.normal(0, volatility)
    exposures = np.linspace(0.5, 1.4, n_assets)
    noise = rng.normal(0, np.linspace(0.005, 0.013, n_assets), (n_days, n_assets))
    return pd.DataFrame(factor[:, None] * exposures + noise,
                        columns=[f"Asset {i + 1}" for i in range(n_assets)])


def allocate(history, rule, estimator):
    n = history.shape[1]
    equal = np.full(n, 1 / n)
    if rule == "equal":
        return equal
    cov = (LedoitWolf().fit(history).covariance_ if estimator == "shrinkage"
           else np.cov(history, rowvar=False))
    cov = cov / np.mean(np.diag(cov))  # Improve scaling for SLSQP.
    vol = np.sqrt(np.diag(cov))

    def objective(w):
        variance = w @ cov @ w
        if rule == "minimum variance":
            return variance
        if rule == "risk parity":
            shares = w * (cov @ w) / variance
            return np.sum((shares - equal) ** 2)
        return -(w @ vol) / np.sqrt(variance)

    opt = minimize(objective, equal, method="SLSQP", bounds=[(0, 1)] * n,
                   constraints={"type": "eq", "fun": lambda w: w.sum() - 1},
                   options={"ftol": 1e-12, "maxiter": 300})
    if not opt.success or not np.isclose(opt.x.sum(), 1):
        raise RuntimeError(opt.message)
    return opt.x


def backtest(returns, rule, estimator):
    records = []
    previous = np.zeros(returns.shape[1])
    for start in range(LOOKBACK, len(returns), REBALANCE):
        history = returns.iloc[start - LOOKBACK:start].to_numpy()
        target = allocate(history, rule, estimator)
        turnover = np.abs(target - previous).sum() / 2 if start > LOOKBACK else 1.0
        weights = target.copy()
        for step, asset_return in enumerate(returns.iloc[start:start + REBALANCE].to_numpy()):
            gross = 1 + float(weights @ asset_return)
            net = gross * (1 - COST_PER_TURNOVER * turnover) if step == 0 else gross
            weights *= (1 + asset_return) / gross
            records.append((net - 1, turnover if step == 0 else 0, weights.max()))
        previous = weights
    return pd.DataFrame(records, columns=["return", "turnover", "largest_weight"])


def summarize(result):
    net = result["return"]
    growth = (1 + net).cumprod().to_numpy()
    drawdown = growth / np.maximum.accumulate(np.r_[1, growth])[1:] - 1
    return {
        "annualized return": growth[-1] ** (TRADING_DAYS / len(net)) - 1,
        "annualized volatility": net.std() * np.sqrt(TRADING_DAYS),
        "max drawdown": drawdown.min(),
        "mean largest weight": result["largest_weight"].mean(),
        "annualized turnover": result["turnover"].sum() * TRADING_DAYS / len(net),
    }


if __name__ == "__main__":
    returns = market_returns()
    specs = [("equal", "none")] + [
        (rule, estimator)
        for rule in ("minimum variance", "risk parity", "maximum diversification")
        for estimator in ("sample", "shrinkage")
    ]
    runs = [backtest(returns, *spec) for spec in specs]
    assert all(len(run) == len(returns) - LOOKBACK for run in runs)
    assert all(np.isfinite(run.to_numpy()).all() for run in runs)
    summary = pd.DataFrame([summarize(run) for run in runs],
                           index=pd.MultiIndex.from_tuples(specs, names=["rule", "covariance"]))
    print(summary.round(4).to_string())
