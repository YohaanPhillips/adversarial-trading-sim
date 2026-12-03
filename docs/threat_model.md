# Threat model (DRAFT v0.1, Week 1)

> Draft written before any attacker exists. Refine it in Week 4 and record every change
> in the changelog at the bottom. Changing the rules after seeing results is how
> projects fool themselves, so keep the history.

## 1. Purpose
Measure how much damage a **budget-limited attacker** can do to a **neural trading model**
(the "victim") inside a **simulated market**, and how much a defence helps.

## 2. Scope and ethics
- **Simulation only.** Nothing in this repository connects to a real exchange, broker, or live
  market data feed, and nothing here should ever be pointed at one. Manipulating real markets
  is illegal.
- Results describe fragility in *this artificial market*. They are not claims about real markets.

## 3. The victim
- A neural network that reads public market data (top-of-book prices and sizes, spread,
  order imbalance, recent returns) and outputs buy, sell, or hold.
- Trained in simulation, then **frozen** before any attack is evaluated.
- Must be profitable **after trading costs** on held-out simulated days, with no attacker
  present, before any attack result is reported (see section 8).

## 4. The attacker: what it CAN do
- Submit limit orders, market orders, and cancellations through the **same interface as every
  other trader**, and nothing else.
- Observe the same **public** information any trader sees: the order book and the trade tape.
- Observe the victim's *behaviour* (what it trades) only through the public tape, never directly.
- Train and search offline, as long as it uses only simulated days from the training seeds.

## 5. The attacker: what it CANNOT do
- Read or modify the victim's weights, code, features, or inputs directly.
- Cancel or alter **other participants'** orders (enforced by the engine and covered by a test).
- Exceed its budget (section 6) in any episode.
- See private state of other traders, or the random seed of the episode.
- Touch anything outside the simulator.

## 6. Budget (what "limited" means)
Each episode the attacker has a budget `B` defined by **all** of the following caps:

| Cap | Meaning | Starting value |
|---|---|---|
| `max_volume` | total shares submitted (orders placed) per episode | to be set in Week 4 |
| `max_exposure` | maximum value of attacker's open orders plus inventory at any moment | to be set in Week 4 |
| `max_messages` | total number of actions (place + cancel) per episode | to be set in Week 4 |

Results are always reported **as a function of the budget**, never for a single hand-picked value.

## 7. Metrics
- **Victim profit** `V`: change in the victim's mark-to-market wealth over an episode, after costs.
- **Damage** `D(B) = mean(V_no_attack) - mean(V_attacked(B))`, averaged over many seeds, with a
  confidence interval.
- **Attacker cost** `C(B)`: the attacker's own net loss over the episode (negative if it
  profits), so an attack that costs more than it destroys is visible as such.
- **Fragility score** `F(B) = D(B) / max(C(B), epsilon)`: victim loss per unit of attacker cost.
  If the attacker *profits* while hurting the victim, report that explicitly instead of a ratio.
  (Open question: confirm in Week 5 that this ratio behaves sensibly; consider also reporting
  the smallest `B` that erases the victim's profit.)

## 8. Evaluation protocol
- **Seed split** (fixed now, never changed): training seeds 0-999, validation seeds 1000-1099,
  **test seeds 2000-2099**. Test seeds are used for final numbers only.
- Compare the attacker against baselines: no attacker, a random-order attacker, a fixed
  spoof-style pattern.
- Report every attacker configuration tried, not only the best one.
- Report spread across seeds, not a single run.

## 9. Known limitations (to repeat in the README)
- The simulator is a simplification: one asset, no fees at the exchange level, no latency, no
  margin limits, self-trades allowed.
- A strong attack in a simple simulator may be weak in a realistic one, and vice versa.

## 10. Changelog
- v0.1: initial draft (Week 1).
