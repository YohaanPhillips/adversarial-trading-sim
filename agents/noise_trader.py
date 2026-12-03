"""A noise trader: acts at random, with no view on where the price is going."""
from __future__ import annotations

from typing import List

import numpy as np

from agents.base import Agent
from sim.models import BUY, SELL, Action, Observation


class NoiseTrader(Agent):
    def __init__(
        self,
        agent_id: str,
        p_act: float = 0.3,
        p_limit: float = 0.6,
        p_market: float = 0.15,
        mean_offset: float = 4.0,
        max_qty: int = 5,
    ) -> None:
        super().__init__(agent_id)
        if p_limit + p_market > 1.0:
            raise ValueError("p_limit + p_market must be <= 1 (the rest is the cancel probability)")
        self.p_act, self.p_limit, self.p_market = p_act, p_limit, p_market
        self.mean_offset, self.max_qty = mean_offset, max_qty

    def act(self, obs: Observation, rng: np.random.Generator) -> List[Action]:
        if rng.random() > self.p_act:
            return []
        roll = rng.random()
        qty = int(rng.integers(1, self.max_qty + 1))
        side = BUY if rng.random() < 0.5 else SELL

        if roll < self.p_limit:
            # Distance from the reference price in ticks. Mostly passive; occasionally crosses the spread.
            offset = int(rng.geometric(1.0 / self.mean_offset)) - 2
            target = obs.reference_price - offset if side == BUY else obs.reference_price + offset
            # Random rounding keeps the result unbiased. (Always rounding the same way makes the
            # price drift in one direction, which an earlier version of this file did.)
            price = int(np.floor(target + rng.random()))
            return [Action.limit(side, max(1, price), qty)]
        if roll < self.p_limit + self.p_market:
            return [Action.market(side, qty)]
        if obs.my_open_orders:
            victim = obs.my_open_orders[int(rng.integers(0, len(obs.my_open_orders)))]
            return [Action.cancel(victim)]
        return []
