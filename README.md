# Adversarial Robustness of Neural Trading Models

How much damage can a budget-limited attacker do to a neural trading model in a simulated market?

**Status: Week 1 of 8, simulator core only.** There is no victim model or attacker yet.

> **Simulation only.** Nothing here connects to a real exchange, broker or live data feed, and it
> should never be pointed at one. Results describe an artificial market, not real markets.
> This is an educational project, not investment advice.

## The idea
1. Build a fake market (a limit order book with trading agents).
2. Train a neural network to trade profitably in it (the **victim**).
3. Train an **attacker** that may only place and cancel orders, never touch the victim's code or data.
4. Measure a **fragility score**: how much the victim loses per unit of attacker cost.
5. Test defences, and test how the victim copes when market conditions change.

The precise rules are in [`docs/threat_model.md`](docs/threat_model.md).

## Quick start

**Windows (PowerShell)**
```powershell
.\setup.ps1
```
If PowerShell blocks the script, run `Set-ExecutionPolicy -Scope Process Bypass` first, then try again.

**macOS / Linux**
```bash
bash setup.sh
```

This creates a virtual environment, installs the packages, runs the tests, and simulates one day.
The plot is saved to `outputs/day_seed42.png`.

Run things manually afterwards (with the environment activated):
```bash
python -m pytest -q                    # all tests
python -m sim.run_day --seed 7         # a different day
python -m sim.run_day --steps 20000 --traders 100
```

## Layout
| Folder | Purpose |
|---|---|
| `sim/` | order book, market engine, shared types, `run_day` script |
| `agents/` | trading agents (noise traders now; more in Week 2) |
| `victim/` | the neural trading model (Week 3) |
| `attacker/` | the attacker (Weeks 4-5) |
| `eval/` | plots and evaluation helpers |
| `tests/` | automated tests |
| `docs/` | threat model and simulator design notes |

## Roadmap
| Week | Focus |
|---|---|
| 1 | Simulator core (done) |
| 2 | Believable market (fat tails, volatility clustering), RL environment, baseline traders |
| 3 | Train the victim |
| 4-5 | Attacker, fragility score |
| 6 | Defences and market-regime shift |
| 7-8 | Final runs, demo, write-up |

## Known limitations
One asset, no exchange fees, no latency, no margin limits, self-trades allowed. The Week 1 market
contains only noise traders, so it behaves like a random walk. See
[`docs/simulator_design.md`](docs/simulator_design.md).
  
## First observations

I compared 10 and 50 noise traders over 5,000 steps on seeds 1 to 3. With 5 times fewer traders the market traded about 5.3 times less. That is expected by construction, because each noise trader acts at the same rate, so volume scales with the number of traders. The more informative differences were a wider average spread (1.97 vs 1.69 ticks) and moments when one side of the book had no quotes. This suggests a thin market is more expensive to trade in and sometimes has no one to trade with. Limitation: three seeds is a small sample, so I treat the price-range difference as a hint, not a result.

## Related work

Adversarial attacks on trading systems have been studied before. This project does not claim to be the first.

- Miot, *Adversarial trading* (arXiv:2101.03128)
- *Gray-box Adversarial Attack of Deep Reinforcement Learning-based Trading Agents* (arXiv:2309.14615)
- Goldblum et al., *Adversarial Attacks on Machine Learning Systems for High-Frequency Trading* (arXiv:2002.09565)
- Faghan et al., *Adversarial Attacks on Deep Algorithmic Trading Policies* (arXiv:2010.11388)
- Wang and Wellman, *Market Manipulation: An Adversarial Learning Framework for Detection and Evasion* (IJCAI 2020)

This project aims to provide an open, tested and reproducible simulator with a budget-limited attacker, a fragility score, a measured defence cost and a regime-shift test. These parts are planned, not yet built.

## Licence
This project is licensed under the MIT License.
