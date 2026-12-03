"""Run one simulated trading day and plot it.

    python -m sim.run_day --seed 42
"""
from __future__ import annotations

import argparse

import numpy as np

from agents.noise_trader import NoiseTrader
from eval.plots import plot_day
from sim.market import Market


def build_market(seed: int, n_traders: int) -> Market:
    agents = [NoiseTrader(f"noise_{i:03d}") for i in range(n_traders)]
    return Market(agents, seed=seed)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run one simulated trading day.")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--steps", type=int, default=5000)
    parser.add_argument("--traders", type=int, default=50)
    parser.add_argument("--out", type=str, default=None, help="where to save the plot")
    args = parser.parse_args()

    market = build_market(args.seed, args.traders)
    market.run(args.steps)

    h = market.history_arrays()
    spread = h["best_ask"] - h["best_bid"]
    out = args.out or f"outputs/day_seed{args.seed}.png"
    plot_day(h, out, title=f"Simulated day (seed={args.seed}, {args.traders} noise traders, {args.steps} steps)")

    print(f"steps run          : {market.step_count}")
    print(f"trades             : {len(market.trades)}")
    print(f"total volume       : {int(h['volume'].sum())} shares")
    print(f"price range (mid)  : {np.nanmin(h['mid']):.1f} to {np.nanmax(h['mid']):.1f}")
    print(f"average spread     : {np.nanmean(spread):.2f} ticks")
    print(f"steps with no quote: {int(np.isnan(h['mid']).sum())}")
    print(f"totals (cash, shares): {market.totals()} "
          f"(started with {market.initial_total_cash}, {market.initial_total_shares})")
    print(f"plot saved to      : {out}")


if __name__ == "__main__":
    main()
