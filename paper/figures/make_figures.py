"""Generates every figure used in paper.tex, directly from the project's
own simulation code (src/eit/*.py) -- no numbers are hand-copied from the
paper's tables. Uses the same Okabe-Ito colorblind-safe palette and
publication style as the sibling tva-antenna and thz-swo-array projects'
own paper/figures/make_figures.py, for a consistent look across this
research program's papers. Run with the repo's figure-generation venv:

    .venv_figs/bin/python paper/figures/make_figures.py

Writes PDF (vector, for LaTeX inclusion) and PNG (quick preview) into
paper/figures/.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPO_ROOT = Path(__file__).resolve().parents[2]
SRC = REPO_ROOT / "src"
sys.path.insert(0, str(SRC))

from eit.layered_dispersion_experiment import run as v1_run  # noqa: E402
from eit.time_reversal_focusing_experiment import run_one as v2_run_one, TAUS_S  # noqa: E402
from eit.lens_focusing_experiment import run_one as v4_run_one  # noqa: E402
from eit.dose_law_experiment import run_pulse_count_reduction  # noqa: E402
from eit.debye_dispersion_experiment import run_one as v6_run_one  # noqa: E402
from eit.debye_rerun_experiment import rerun_v2_one as v7_rerun_v2_one  # noqa: E402

OUT = Path(__file__).resolve().parent
OUT.mkdir(exist_ok=True)

# ----------------------------------------------------------------------
# Shared publication style (identical palette/rcParams to tva-antenna's
# and thz-swo-array's paper/figures/make_figures.py)
# ----------------------------------------------------------------------
COLOR = {
    "blue": "#0072B2",
    "orange": "#E69F00",
    "green": "#009E73",
    "red": "#D55E00",
    "purple": "#CC79A7",
    "skyblue": "#56B4E9",
    "yellow": "#CCA300",
    "gray": "#6B6B6B",
    "black": "#222222",
}

plt.rcParams.update({
    "text.usetex": True,
    "text.latex.preamble": r"\usepackage{amsmath}\usepackage{amssymb}",
    "font.family": "serif",
    "font.size": 9.5,
    "axes.titlesize": 10.5,
    "axes.labelsize": 9.5,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "legend.fontsize": 8,
    "axes.edgecolor": "#444444",
    "axes.linewidth": 0.8,
    "axes.grid": True,
    "grid.color": "#DDDDDD",
    "grid.linewidth": 0.6,
    "axes.axisbelow": True,
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.03,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})


def style_axes(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def save(fig, name):
    fig.savefig(OUT / f"{name}.pdf")
    fig.savefig(OUT / f"{name}.png")
    plt.close(fig)
    print(f"wrote {name}.pdf / .png")


# ========================================================================
# Fig 1: V1 -- flat-model attenuation and broadening vs. depth
# ========================================================================

def fig_core_attenuation():
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.7))
    results = v1_run()
    depths_cm = [r[0] * 100 for r in results]
    peak_ratio = [r[1] for r in results]
    fwhm_ratio = [r[2] for r in results]

    ax = axes[0]
    ax.semilogy(depths_cm, peak_ratio, "o-", color=COLOR["blue"], lw=1.8, ms=4)
    ax.set_xlabel("depth (cm)")
    ax.set_ylabel("peak field ratio to launched")
    ax.set_title("(a) V1: attenuation vs.\\ depth")
    style_axes(ax)

    ax = axes[1]
    ax.plot(depths_cm, fwhm_ratio, "o-", color=COLOR["orange"], lw=1.8, ms=4)
    ax.axhline(1.0, color=COLOR["gray"], lw=0.8, ls="--")
    ax.set_xlabel("depth (cm)")
    ax.set_ylabel("FWHM ratio to launched")
    ax.set_title("(b) V1: broadening vs.\\ depth")
    ax.set_ylim(0.95, 1.10)
    style_axes(ax)

    fig.tight_layout()
    save(fig, "fig_core_attenuation")


# ========================================================================
# Fig 2: V2 -- matched-filter / Wiener pre-compensation vs. pulse width
# (flat tissue model), depth = 4 cm
# ========================================================================

def fig_precompensation():
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.7))
    depth_m = 0.04
    taus_ns = [t * 1e9 for t in TAUS_S]
    mf_peak, w_peak, mf_fwhm, w_fwhm = [], [], [], []
    for tau in TAUS_S:
        r = v2_run_one(depth_m, tau)
        mf_peak.append(r["peak_ratio_mf"])
        w_peak.append(r["peak_ratio_wiener"])
        mf_fwhm.append(r["fwhm_ratio_mf"])
        w_fwhm.append(r["fwhm_ratio_wiener"])

    ax = axes[0]
    ax.plot(taus_ns, mf_peak, "o-", color=COLOR["blue"], lw=1.8, ms=4, label="matched filter")
    ax.plot(taus_ns, w_peak, "o-", color=COLOR["purple"], lw=1.8, ms=4, label="Wiener")
    ax.axhline(1.0, color=COLOR["gray"], lw=0.8, ls="--")
    ax.invert_xaxis()
    ax.set_xlabel(r"pulse width $\tau$ (ns)")
    ax.set_ylabel("peak ratio vs.\\ naive")
    ax.set_title("(a) V2: peak gain, flat model")
    ax.legend(frameon=False, loc="upper left")
    style_axes(ax)

    ax = axes[1]
    ax.plot(taus_ns, mf_fwhm, "o-", color=COLOR["blue"], lw=1.8, ms=4, label="matched filter")
    ax.plot(taus_ns, w_fwhm, "o-", color=COLOR["purple"], lw=1.8, ms=4, label="Wiener")
    ax.axhline(1.0, color=COLOR["gray"], lw=0.8, ls="--")
    ax.invert_xaxis()
    ax.set_xlabel(r"pulse width $\tau$ (ns)")
    ax.set_ylabel("FWHM ratio vs.\\ naive")
    ax.set_title("(b) V2: focal width, flat model")
    ax.legend(frameon=False, loc="upper left")
    style_axes(ax)

    fig.tight_layout()
    save(fig, "fig_precompensation")


# ========================================================================
# Fig 3: V4 (lens x time-reversal interaction) + V5 (dose/pulse-count),
# both flat tissue model, tau = 0.1 ns, depth = 4 cm
# ========================================================================

def fig_lens_and_dose():
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.9))
    depth_m, tau_s = 0.04, 0.1e-9
    v4 = v4_run_one(depth_m, tau_s)

    ax = axes[0]
    labels = ["lens\nalone", "TR\nalone", "product\n(predicted)", "stacked\n(naive)", "re-opt."]
    values = [v4["lens_gain"], v4["tr_gain"], v4["product_predicted"],
              v4["stacked_gain"], v4["reoptimized_gain"]]
    colors = [COLOR["orange"], COLOR["blue"], COLOR["gray"], COLOR["green"], COLOR["purple"]]
    ax.bar(labels, values, color=colors)
    ax.axhline(1.0, color=COLOR["black"], lw=0.8, ls="--")
    ax.set_ylabel("peak ratio vs.\\ naive")
    ax.set_title(r"(a) V4: lens $\times$ TR, $\tau{=}0.1$ns")
    ax.tick_params(axis="x", labelsize=7.5)
    style_axes(ax)

    ax = axes[1]
    reduction = run_pulse_count_reduction(depth_m=depth_m, tau_s=tau_s)
    labels2 = ["naive", "time-\nreversal", "lens\nalone", "lens+TR\ncombined"]
    values2 = [reduction["naive"], reduction["tr"], reduction["lens"], reduction["combined"]]
    ax.bar(labels2, values2, color=[COLOR["gray"], COLOR["blue"], COLOR["orange"], COLOR["green"]])
    ax.set_ylabel(r"$N_{\mathrm{required}}$ vs.\\ naive dose target")
    ax.set_title(r"(b) V5: pulse count, $\tau{=}0.1$ns")
    style_axes(ax)

    fig.tight_layout()
    save(fig, "fig_lens_and_dose")


# ========================================================================
# Fig 4 (the throughline): V6 real dispersion is much stronger than the
# flat model assumed, and V7 shows time-reversal's gain under the
# realistic channel substantially exceeds the flat-model estimate
# ========================================================================

def fig_debye_revision():
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.9))
    taus_ns = [t * 1e9 for t in TAUS_S]

    ax = axes[0]
    for depth_m, color, label in [(0.04, COLOR["blue"], "4 cm"), (0.06, COLOR["red"], "6 cm")]:
        fwhm_ratios = [v6_run_one(depth_m, tau)[1] for tau in TAUS_S]
        ax.semilogy(taus_ns, fwhm_ratios, "o-", color=color, lw=1.8, ms=4, label=label)
    ax.axhline(1.0, color=COLOR["gray"], lw=0.8, ls="--")
    ax.invert_xaxis()
    ax.set_xlabel(r"pulse width $\tau$ (ns)")
    ax.set_ylabel("FWHM ratio to launched")
    ax.set_title("(a) V6: Debye broadening vs.\\ flat")
    ax.legend(frameon=False, loc="upper right")
    style_axes(ax)

    ax = axes[1]
    depth_m = 0.04
    flat_peak = [v2_run_one(depth_m, tau)["peak_ratio_mf"] for tau in TAUS_S]
    debye_peak = [v7_rerun_v2_one(depth_m, tau)["peak_ratio_mf"] for tau in TAUS_S]
    ax.semilogy(taus_ns, flat_peak, "o-", color=COLOR["gray"], lw=1.8, ms=4, label="flat model")
    ax.semilogy(taus_ns, debye_peak, "o-", color=COLOR["green"], lw=1.8, ms=4, label="Debye model")
    ax.axhline(1.0, color=COLOR["black"], lw=0.8, ls="--")
    ax.invert_xaxis()
    ax.set_xlabel(r"pulse width $\tau$ (ns)")
    ax.set_ylabel("matched-filter peak ratio vs.\\ naive")
    ax.set_title("(b) V7: TR gain, flat vs.\\ Debye")
    ax.legend(frameon=False, loc="upper left")
    style_axes(ax)

    fig.tight_layout()
    save(fig, "fig_debye_revision")


if __name__ == "__main__":
    fig_core_attenuation()
    fig_precompensation()
    fig_lens_and_dose()
    fig_debye_revision()
