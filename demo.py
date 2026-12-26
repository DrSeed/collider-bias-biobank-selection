"""Show how selecting on a shared consequence creates associations.
Writes figures/demo.png and results/summary.csv."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from collider import (simulate_population, berkson_selection, correlation,
                      ols_slope)

SEED = 67
N = 200_000
SELECTION_STRENGTHS = [0.0, 0.25, 0.5, 0.75, 1.0, 1.5]
TRUE_RHOS = [0.0, 0.3]
N_REPS = 5


def main():
    os.makedirs("figures", exist_ok=True)
    os.makedirs("results", exist_ok=True)
    rng = np.random.default_rng(SEED)

    rows = []
    for rho in TRUE_RHOS:
        for beta in SELECTION_STRENGTHS:
            reps = []
            for _ in range(N_REPS):
                pop = simulate_population(rng, N, rho=rho, beta_x=beta,
                                          beta_y=beta)
                s = pop["selected"]
                weights = 1.0 / pop["p_select"][s]
                reps.append(dict(
                    participation_rate=float(s.mean()),
                    population_corr=correlation(pop["x"], pop["y"]),
                    selected_corr=correlation(pop["x"][s], pop["y"][s]),
                    population_slope=ols_slope(pop["x"], pop["y"]),
                    selected_slope=ols_slope(pop["x"][s], pop["y"][s]),
                    ipw_slope=ols_slope(pop["x"][s], pop["y"][s], weights)))
            r = pd.DataFrame(reps)
            rows.append(dict(table="selection", true_rho=rho,
                             selection_strength=beta,
                             **r.mean().to_dict(),
                             ipw_slope_sd=float(r.ipw_slope.std())))
    df = pd.DataFrame(rows)

    berk = []
    for threshold in [0.5, 1.0, 1.5, 2.0]:
        b = berkson_selection(rng, N, rho=0.0, threshold=threshold)
        s = b["selected"]
        berk.append(dict(table="berkson", threshold=threshold,
                         participation_rate=float(s.mean()),
                         population_corr=correlation(b["x"], b["y"]),
                         selected_corr=correlation(b["x"][s], b["y"][s])))
    bdf = pd.DataFrame(berk)
    pd.concat([df, bdf], ignore_index=True).to_csv("results/summary.csv",
                                                   index=False)

    pop = simulate_population(rng, 20000, rho=0.0, beta_x=1.0, beta_y=1.0)
    s = pop["selected"]

    fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.6))

    ax = axes[0]
    ax.scatter(pop["x"][~s], pop["y"][~s], s=3, alpha=0.12, color="#BBBBBB",
               label="not in the study")
    ax.scatter(pop["x"][s], pop["y"][s], s=4, alpha=0.3, color="#C44E52",
               label="participants")
    for mask, colour in ((np.ones_like(s, dtype=bool), "k"), (s, "#C44E52")):
        slope = ols_slope(pop["x"][mask], pop["y"][mask])
        xs = np.linspace(-3.5, 3.5, 10)
        ax.plot(xs, slope * xs + np.mean(pop["y"][mask]) -
                slope * np.mean(pop["x"][mask]), color=colour, lw=2)
    ax.set_xlabel("Trait X")
    ax.set_ylabel("Trait Y")
    ax.set_title(f"Truly independent (population r = "
                 f"{correlation(pop['x'], pop['y']):.3f}),\n"
                 f"r = {correlation(pop['x'][s], pop['y'][s]):.3f} among participants")
    ax.legend(fontsize=8, markerscale=3)
    ax.grid(alpha=0.3)

    ax = axes[1]
    for rho, style in ((0.0, "o-"), (0.3, "s-")):
        sub = df[(df.table == "selection") & (df.true_rho == rho)]
        line, = ax.plot(sub.selection_strength, sub.selected_corr, style,
                        label=f"observed in participants (true r = {rho})")
        ax.axhline(rho, color=line.get_color(), ls="--", lw=1)
    ax.set_xlabel("How strongly each trait raises participation")
    ax.set_ylabel("Correlation among participants")
    ax.set_title("Dashed lines are the truth")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)

    ax = axes[2]
    sub = df[(df.table == "selection") & (df.true_rho == 0.3)]
    x = np.arange(len(sub))
    width = 0.27
    ax.bar(x - width, sub.population_slope, width, label="whole population")
    ax.bar(x, sub.selected_slope, width, label="participants only")
    ax.bar(x + width, sub.ipw_slope, width, label="participants, IP-weighted")
    ax.axhline(0.3, color="k", ls="--", lw=1, label="truth (0.30)")
    ax.set_xticks(x, [f"{v:g}" for v in sub.selection_strength], fontsize=8)
    ax.set_xlabel("Selection strength")
    ax.set_ylabel("Estimated slope of Y on X")
    ax.set_title("Reweighting, when you know the selection model")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3, axis="y")

    fig.suptitle("Collider bias: conditioning on a shared consequence",
                 fontsize=13)
    fig.tight_layout()
    fig.savefig("figures/demo.png", dpi=130)

    print(df.to_string(index=False, float_format=lambda v: f"{v:.4f}"))
    print()
    print(bdf.to_string(index=False, float_format=lambda v: f"{v:.4f}"))


if __name__ == "__main__":
    main()
