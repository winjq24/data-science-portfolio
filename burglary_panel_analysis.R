# STAT4011 extension. Run with Rscript; requires MASS and sandwich.
# These are simulated counts, independent of the original NYC results.
set.seed(4011)
months <- seq.Date(as.Date("2017-01-01"), by = "month", length.out = 72)
panel <- expand.grid(
  precinct = factor(sprintf("P%02d", 1:18)),
  month = months,
  premises = factor(c("Residential", "Commercial")),
  KEEP.OUT.ATTRS = FALSE
)
panel$month_index <- match(panel$month, months)
panel$season <- factor(format(panel$month, "%m"))
panel$post <- as.integer(panel$month >= as.Date("2020-03-01"))
precinct_effect <- rnorm(18, sd = 0.35)
month_effect <- as.numeric(arima.sim(list(ar = 0.45), n = length(months), sd = 0.12))
residential <- as.integer(panel$premises == "Residential")
eta <- 2.3 + precinct_effect[as.integer(panel$precinct)] +
  month_effect[panel$month_index] + 0.25 * residential -
  0.35 * panel$post + 0.25 * residential * panel$post +
  0.18 * sin(2 * pi * panel$month_index / 12)
panel$count <- rnbinom(nrow(panel), mu = exp(eta), size = 4)

formula <- count ~ premises * post + precinct + season
cutoff <- months[61]
train <- subset(panel, month < cutoff)
holdout <- subset(panel, month >= cutoff)
pois <- glm(formula, data = train, family = poisson())
nb <- MASS::glm.nb(formula, data = train)

diagnostic <- function(model) {
  c(
    pearson_dispersion = sum(residuals(model, type = "pearson")^2) / df.residual(model),
    holdout_mae = mean(abs(holdout$count - predict(model, newdata = holdout, type = "response")))
  )
}

# Sum scores at the month level before computing the lagged covariance.
month_hac <- function(model, month, lag = 3L) {
  score <- sandwich::estfun(model)
  aggregated <- rowsum(score, group = month, reorder = TRUE)
  meat <- crossprod(aggregated)
  for (k in seq_len(lag)) {
    cross <- crossprod(aggregated[(k + 1):nrow(aggregated), , drop = FALSE],
                       aggregated[1:(nrow(aggregated) - k), , drop = FALSE])
    meat <- meat + (1 - k / (lag + 1)) * (cross + t(cross))
  }
  bread <- sandwich::bread(model)
  bread %*% meat %*% bread / nrow(score)^2
}

coefficient <- "premisesResidential:post"
effect <- coef(nb)[coefficient]
interval <- function(vcov) {
  se <- sqrt(vcov[coefficient, coefficient])
  exp(c(estimate = unname(effect), lower = unname(effect - 1.96 * se),
        upper = unname(effect + 1.96 * se)))
}
diagnostics <- rbind(Poisson = diagnostic(pois), NegBinomial = diagnostic(nb))
intervals <- rbind(
  model_based = interval(vcov(nb)),
  precinct_clustered = interval(sandwich::vcovCL(nb, cluster = train$precinct)),
  month_hac = interval(month_hac(nb, train$month_index))
)
stopifnot(max(train$month) < min(holdout$month), all(is.finite(intervals)))
print(round(diagnostics, 3))
cat("\nRatio of post-period rate changes, residential vs. commercial\n")
print(round(intervals, 3))
