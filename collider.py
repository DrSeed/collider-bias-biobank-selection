"""Collider bias: how studying volunteers creates associations that are not
there.

If two independent things both make you more likely to be in the study, then
among the people who ARE in the study they become negatively associated:
someone who got in without one of them probably has the other. Nothing causes
anything; conditioning on the shared consequence is enough.
"""
import numpy as np


def simulate_population(rng, n=200_000, rho=0.0, beta_x=1.0, beta_y=1.0,
                        intercept=-1.0):
    """Two traits and a participation decision that depends on both.

    `rho` is the true correlation between the traits (0 = genuinely
    independent). Participation is logistic in both, so `beta_x` and `beta_y`
    control how strongly each one drags people into the study.
    """
    cov = np.array([[1.0, rho], [rho, 1.0]])
    traits = rng.multivariate_normal([0.0, 0.0], cov, size=n)
    x, y = traits[:, 0], traits[:, 1]
    logit = intercept + beta_x * x + beta_y * y
    p = 1 / (1 + np.exp(-logit))
    selected = rng.random(n) < p
    return dict(x=x, y=y, p_select=p, selected=selected)


def correlation(x, y):
    if len(x) < 3:
        return np.nan
    return float(np.corrcoef(x, y)[0, 1])


def ols_slope(x, y, weights=None):
    """Slope of y on x, optionally weighted. Weighting by 1/P(selected)
    reconstructs the population when the selection model is known."""
    w = np.ones_like(x) if weights is None else np.asarray(weights, float)
    w = w / w.sum()
    mx, my = np.sum(w * x), np.sum(w * y)
    cov = np.sum(w * (x - mx) * (y - my))
    var = np.sum(w * (x - mx) ** 2)
    return float(cov / var) if var > 0 else np.nan


def berkson_selection(rng, n=200_000, rho=0.0, threshold=1.2):
    """The original hospital version: you are in the sample if either trait is
    extreme. No probabilities, no logistic model — the same bias appears.
    """
    cov = np.array([[1.0, rho], [rho, 1.0]])
    traits = rng.multivariate_normal([0.0, 0.0], cov, size=n)
    x, y = traits[:, 0], traits[:, 1]
    selected = (x > threshold) | (y > threshold)
    return dict(x=x, y=y, selected=selected)
