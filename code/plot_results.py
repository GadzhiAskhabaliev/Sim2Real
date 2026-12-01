#!/usr/bin/env python3
"""Build the four result figures used in the report."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
RES = ROOT / "results"
FIG.mkdir(exist_ok=True)
RES.mkdir(exist_ok=True)

# Colorblind-friendly, print-safe
C_ACT = "#1f4e79"
C_PI0 = "#c45c26"
C_SOFT = "#5b8c5a"
C_DEF = "#1f4e79"
C_STIFF = "#8b3a3a"
C_MUTED = "#6b6b6b"


def wilson(k: int, n: int, z: float = 1.96):
    p = k / n
    den = 1 + z * z / n
    center = (p + z * z / (2 * n)) / den
    half = (z / den) * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return p, center - half, center + half


def style_ax(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    ax.set_axisbelow(True)


def fig_baseline():
    labels = ["ACT", "π0"]
    ks = [19, 13]
    n = 27
    rates, los, his = [], [], []
    for k in ks:
        p, lo, hi = wilson(k, n)
        rates.append(100 * p)
        los.append(100 * lo)
        his.append(100 * hi)
    yerr = np.vstack([np.array(rates) - np.array(los), np.array(his) - np.array(rates)])

    fig, ax = plt.subplots(figsize=(5.2, 3.6), dpi=160)
    bars = ax.bar(labels, rates, color=[C_ACT, C_PI0], width=0.55, edgecolor="black", linewidth=0.6)
    ax.errorbar(labels, rates, yerr=yerr, fmt="none", ecolor="black", capsize=4, linewidth=1.1)
    for b, k, r in zip(bars, ks, rates):
        ax.text(b.get_x() + b.get_width() / 2, r + 2.5, f"{k}/{n}\n{r:.1f}%", ha="center", va="bottom", fontsize=9)
    ax.set_ylim(0, 100)
    ax.set_ylabel("Success rate (%)")
    ax.set_title("Baseline rope routing (27 episodes)")
    style_ax(ax)
    fig.tight_layout()
    out = FIG / "fig1_baseline_success.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def fig_stiffness():
    labels = ["0.5×\n(softer)", "1.0×\n(default)", "2.0×\n(stiffer)"]
    ks = [20, 19, 25]
    n = 27
    rates, los, his = [], [], []
    for k in ks:
        p, lo, hi = wilson(k, n)
        rates.append(100 * p)
        los.append(100 * lo)
        his.append(100 * hi)
    yerr = np.vstack([np.array(rates) - np.array(los), np.array(his) - np.array(rates)])
    colors = [C_SOFT, C_DEF, C_STIFF]

    fig, ax = plt.subplots(figsize=(5.8, 3.6), dpi=160)
    bars = ax.bar(labels, rates, color=colors, width=0.6, edgecolor="black", linewidth=0.6)
    ax.errorbar(range(3), rates, yerr=yerr, fmt="none", ecolor="black", capsize=4, linewidth=1.1)
    for b, k, r in zip(bars, ks, rates):
        ax.text(b.get_x() + b.get_width() / 2, r + 2.2, f"{k}/{n}\n{r:.1f}%", ha="center", va="bottom", fontsize=9)
    ax.set_ylim(0, 105)
    ax.set_ylabel("ACT success rate (%)")
    ax.set_title("Rope stiffness sweep (ACT, same 27 starts)")
    style_ax(ax)
    fig.tight_layout()
    out = FIG / "fig2_stiffness_sweep.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def fig_detector():
    # TPR / TNR pairs
    names = ["ACT\n(calib.)", "π0\n(transfer)", "ACT\n0.5×", "ACT\n2.0×"]
    tpr = [0.625, 0.643, 0.429, 0.500]
    tnr = [1.000, 1.000, 0.950, 0.920]
    x = np.arange(len(names))
    w = 0.36

    fig, ax = plt.subplots(figsize=(6.4, 3.6), dpi=160)
    b1 = ax.bar(x - w / 2, [100 * v for v in tpr], w, label="True positive rate", color=C_STIFF, edgecolor="black", linewidth=0.5)
    b2 = ax.bar(x + w / 2, [100 * v for v in tnr], w, label="True negative rate", color=C_SOFT, edgecolor="black", linewidth=0.5)
    ax.set_xticks(x)
    ax.set_xticklabels(names)
    ax.set_ylim(0, 115)
    ax.set_ylabel("Rate (%)")
    ax.set_title("Failure detector (clip-distance)")
    ax.legend(frameon=False, loc="upper right")
    style_ax(ax)
    fig.tight_layout()
    out = FIG / "fig3_detector_metrics.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def fig_retry():
    labels = ["First attempt", "Within 3 attempts"]
    ks = [19, 19]
    n = 27
    rates = [100 * k / n for k in ks]

    fig, ax = plt.subplots(figsize=(5.2, 3.6), dpi=160)
    bars = ax.bar(labels, rates, color=[C_ACT, C_MUTED], width=0.55, edgecolor="black", linewidth=0.6)
    for b, k, r in zip(bars, ks, rates):
        ax.text(b.get_x() + b.get_width() / 2, r + 2.5, f"{k}/{n}\n{r:.1f}%", ha="center", va="bottom", fontsize=9)
    ax.set_ylim(0, 100)
    ax.set_ylabel("Success rate (%)")
    ax.set_title("ACT retry with detector (identical restart seed)")
    ax.text(0.5, 0.08, "Recovered by retry: 0", transform=ax.transAxes, ha="center", fontsize=10, color="#333")
    style_ax(ax)
    fig.tight_layout()
    out = FIG / "fig4_retry.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def write_results_json():
    payload = {
        "hardware": "NVIDIA Tesla V100 32GB",
        "n_episodes": 27,
        "baseline": {
            "ACT": {"k": 19, "n": 27, "rate": 0.704, "ci95": [0.515, 0.841]},
            "pi0": {"k": 13, "n": 27, "rate": 0.481, "ci95": [0.307, 0.660]},
        },
        "stiffness_ACT": {
            "0.5x": {"k": 20, "n": 27, "rate": 0.741},
            "1.0x": {"k": 19, "n": 27, "rate": 0.704},
            "2.0x": {"k": 25, "n": 27, "rate": 0.926},
        },
        "detector": {
            "type": "clip_distance",
            "params": {"dist_thr": 0.13, "min_steps": 400, "consec": 45},
            "ACT_calib": {"tpr": 0.625, "tnr": 1.0, "balanced_acc": 0.8125, "mean_detect_step": 444},
            "pi0_transfer": {"tpr": 0.643, "tnr": 1.0, "balanced_acc": 0.821},
        },
        "retry_ACT": {
            "SR_at_1": {"k": 19, "n": 27, "rate": 0.704},
            "SR_at_most_3": {"k": 19, "n": 27, "rate": 0.704},
            "recovered": 0,
            "note": "Identical seed restart; ACT deterministic so retries match the first attempt.",
        },
    }
    out = RES / "summary.json"
    out.write_text(json.dumps(payload, indent=2))
    return out


def main():
    paths = [fig_baseline(), fig_stiffness(), fig_detector(), fig_retry(), write_results_json()]
    for p in paths:
        print("wrote", p)


if __name__ == "__main__":
    main()
