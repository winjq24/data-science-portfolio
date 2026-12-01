# STAT4011 count-modeling demonstration using simulated complaint counts.
# Run: Rscript burglary_count_demo.R
# Requires MASS. The simulated results do not describe actual NYC complaints.

set.seed(4011)

panel <- expand.grid(
  precinct = factor(seq_len(12)),
  month = seq_len(36),
  premises = factor(c("Residential", "Commercial"))
)
panel$season <- factor((panel$month - 1L) %% 12L + 1L)
precinct_effect <- rnorm(12, sd = 0.30)
log_mean <- 2.1 +
  precinct_effect[as.integer(panel$precinct)] +
  0.35 * (panel$premises == "Residential") +
  0.20 * sin(2 * pi * panel$month / 12)
panel$count <- rnbinom(nrow(panel), mu = exp(log_mean), size = 3)

model_formula <- count ~ premises + precinct + season
poisson_fit <- glm(model_formula, data = panel, family = poisson())
negative_binomial_fit <- MASS::glm.nb(model_formula, data = panel)

pearson_dispersion <- function(model) {
  sum(residuals(model, type = "pearson")^2) / df.residual(model)
}

comparison <- data.frame(
  model = c("Poisson", "Negative binomial"),
  pearson_dispersion = c(
    pearson_dispersion(poisson_fit),
    pearson_dispersion(negative_binomial_fit)
  )
)
stopifnot(all(is.finite(comparison$pearson_dispersion)))
print(comparison, row.names = FALSE, digits = 3)
