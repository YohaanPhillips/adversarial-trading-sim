"""Base class for anything that trades in the simulated market."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List

import numpy as np

from sim.models import Action, Observation


class Agent(ABC):
    def __init__(self, agent_id: str) -> None:
        self.agent_id = agent_id

    @abstractmethod
    def act(self, obs: Observation, rng: np.random.Generator) -> List[Action]:
        """Look at the market and return zero or more actions."""
