"""Plot one simulated day: prices, spread and traded volume."""
from __future__ import annotations

from pathlib import Path
from typing import Dict

import matplotlib

matplotlib.use("Agg")  # draw to a file; no window needed
import matplotlib.pyplot as plt
import numpy as np


def plot_day(history: Dict[str, np.ndarray], path: str, title: str = "Simulated trading day") -> None:
    steps = np.arange(len(history["mid"]))
    fig, axes = plt.subplots(3, 1, figsize=(11, 8), sharex=True, gridspec_kw={"height_ratios": [3, 1, 1]})

    ax = axes[0]
    ax.fill_between(steps, history["best_bid"], history["best_ask"], color="tab:blue", alpha=0.25, label="bid-ask band")
    ax.plot(steps, history["mid"], color="tab:blue", lw=1.0, label="mid price")
    ax.step(steps, history["last_price"], color="tab:orange", lw=0.8, where="post", label="last trade")
    ax.set_ylabel("price (ticks)")
    ax.set_title(title)
    ax.legend(loc="upper left", fontsize=8)

    spread = history["best_ask"] - history["best_bid"]
    axes[1].plot(steps, spread, color="tab:green", lw=0.8)
    axes[1].set_ylabel("spread")

    vol = history["volume"]
    window = max(1, min(50, len(vol)))
    smooth = np.convolve(vol, np.ones(window) / window, mode="same")
    axes[2].bar(steps, vol, color="lightgray", width=1.0)
    axes[2].plot(steps, smooth, color="tab:red", lw=1.0, label=f"{window}-step average")
    axes[2].set_ylabel("volume")
    axes[2].set_xlabel("step")
    axes[2].legend(loc="upper left", fontsize=8)

    fig.tight_layout()
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=130)
    plt.close(fig)
