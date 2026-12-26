# Collider Bias in Biobank Selection

> Two traits with no relationship whatsoever. Among the people who volunteered for your study, they correlate at -0.26. Nothing caused anything.

## Demo Output

![Demo](figures/demo.png)

Produced from simulated populations by `demo.py`: participants and non-participants with their fitted lines, the correlation among participants as selection strengthens, and what inverse-probability weighting recovers.

## Why This Exists

Nobody has a random sample. Biobank volunteers are healthier, wealthier and older than the population; hospital series are people sick enough to be admitted; cell lines are the ones that grew. If two independent factors both raise the chance of being included, then among those included they are negatively associated — knowing someone got in without factor A makes factor B more likely. The association is manufactured entirely by the selection, and it looks exactly like a finding.

## How It Works

| Function | What it does |
|----------|--------------|
| `simulate_population` | Two traits with a known true correlation; participation is logistic in both |
| `berkson_selection` | The 1946 hospital version: included if *either* trait is extreme |
| `correlation` / `ols_slope` | Plain and weighted estimates |
| Weighted `ols_slope` | Weighting participants by 1/P(selected) reconstructs the population — when the selection model is known |

## Results

200,000 people per simulation, 5 replicates, ~27-37% participating.

| True correlation | Selection strength | Correlation in the population | Correlation among participants |
|------------------|--------------------|-------------------------------|--------------------------------|
| 0.0 | 0.00 | -0.002 | 0.001 |
| 0.0 | 0.50 | 0.000 | **-0.050** |
| 0.0 | 1.00 | 0.002 | **-0.160** |
| 0.0 | 1.50 | 0.001 | **-0.263** |
| 0.3 | 0.00 | 0.300 | 0.302 |
| 0.3 | 0.50 | 0.301 | 0.242 |
| 0.3 | 1.00 | 0.301 | 0.115 |
| 0.3 | 1.50 | 0.301 | **0.004** |

It runs in both directions. With no true association, selection manufactures one of -0.26. With a real association of 0.30, selection erases it completely — the participants show 0.004, and a study of them would conclude, with enormous precision and 70,000 participants, that there is nothing there.

Berkson's original version is blunter still. Include someone if *either* trait exceeds a threshold:

| Threshold | Participation | Population r | Participant r |
|-----------|---------------|--------------|---------------|
| 0.5 | 52% | -0.003 | -0.450 |
| 1.0 | 29% | -0.001 | -0.566 |
| 1.5 | 13% | -0.001 | -0.658 |
| 2.0 |  5% | -0.002 | **-0.735** |

A correlation of -0.74 between two variables that were generated independently, from a sample of 9,000 people.

Inverse-probability weighting fixes it, if you know the selection model. At a true slope of 0.30 it returns 0.30 at every selection strength — but the standard deviation across replicates grows from 0.001 to 0.024 as selection gets stronger, because the weights become extreme. The correction is unbiased and increasingly imprecise, and it needs a selection model you almost never have.

## When NOT to Use This

- **As an argument against all biobank research.** Collider bias is specific: it needs a variable that both exposure and outcome influence, and conditioning on it. Plenty of analyses do not.
- **Inverse-probability weighting without a selection model.** Guessing the participation model badly can make things worse than leaving it alone. Sensitivity analysis beats a confident correction.
- **Adjusting for everything available.** Adjusting for a collider *creates* bias. "Control for more covariates" is not automatically more careful; draw the causal graph first.
- **These exact magnitudes.** The size of the induced association depends on how strongly each factor drives selection, which is a property of your study, not a universal constant.

## The Uncomfortable Truth

Collider bias does not look like bias. It gets stronger as your sample grows, it has tight confidence intervals, it survives every multiple-testing correction, and it passes every diagnostic that checks for noise — because it is not noise. The two famous cases, the obesity paradox and the early COVID smoking results, both came out of large, careful, well-analysed datasets. The problem was never in the analysis; it was in who got measured.

## Further Reading

- Berkson J. "Limitations of the application of fourfold table analysis to hospital data." Biometrics Bulletin (1946).
- Hernán M. A., Hernández-Díaz S. & Robins J. M. "A structural approach to selection bias." Epidemiology (2004).
- Fry A. et al. "Comparison of sociodemographic and health-related characteristics of UK Biobank participants with those of the general population." American Journal of Epidemiology (2017).
- Munafò M. R., Tilling K., Taylor A. E., Evans D. M. & Davey Smith G. "Collider scope: when selection bias can substantially influence observed associations." International Journal of Epidemiology (2018).
- Griffith G. J. et al. "Collider bias undermines our understanding of COVID-19 disease risk and severity." Nature Communications (2020).
