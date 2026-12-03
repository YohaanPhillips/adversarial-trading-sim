"""Market-level properties: conservation, determinism, safety rules."""
import numpy as np
import pytest

from agents.base import Agent
from agents.noise_trader import NoiseTrader
from sim.market import Market
from sim.models import Action


def make_market(seed, n=20):
    return Market([NoiseTrader(f"n{i}") for i in range(n)], seed=seed)


@pytest.mark.parametrize("seed", range(10))
def test_cash_and_shares_are_conserved(seed):
    market = make_market(seed)
    market.run(500)
    assert len(market.trades) > 0, "test is meaningless if nothing traded"
    totals = market.totals()
    assert totals["cash"] == market.initial_total_cash
    assert totals["shares"] == market.initial_total_shares


def test_every_single_trade_moves_equal_cash_and_shares():
    market = make_market(seed=3)
    market.run(200)
    cash = {a: acct.cash for a, acct in market.accounts.items()}
    # Rebuild balances purely from the trade log and compare with the live accounts.
    rebuilt = {a: 1_000_000 for a in cash}
    shares = {a: 100 for a in cash}
    for t in market.trades:
        rebuilt[t.buyer_id] -= t.price * t.qty
        rebuilt[t.seller_id] += t.price * t.qty
        shares[t.buyer_id] += t.qty
        shares[t.seller_id] -= t.qty
    assert rebuilt == cash
    assert shares == {a: acct.shares for a, acct in market.accounts.items()}


def test_same_seed_gives_identical_day():
    a, b = make_market(seed=7), make_market(seed=7)
    a.run(400)
    b.run(400)
    assert a.trades == b.trades
    ha, hb = a.history_arrays(), b.history_arrays()
    for key in ha:
        np.testing.assert_array_equal(ha[key], hb[key])  # NaN == NaN here


def test_different_seeds_give_different_days():
    a, b = make_market(seed=1), make_market(seed=2)
    a.run(400)
    b.run(400)
    assert a.trades != b.trades


def test_book_is_never_crossed_during_a_run():
    market = make_market(seed=5)
    for _ in range(300):
        market.step()
        assert not market.book.is_crossed()


class _Scripted(Agent):
    """Plays a fixed list of action-lists, one list per step."""

    def __init__(self, agent_id, script):
        super().__init__(agent_id)
        self.script = list(script)

    def act(self, obs, rng):
        return self.script.pop(0) if self.script else []


def test_agent_cannot_cancel_someone_elses_order():
    owner = _Scripted("owner", [[Action.limit("sell", 1010, 5)], [], []])
    thief = _Scripted("thief", [[], [], []])
    market = Market([owner, thief], seed=0)
    market.step()
    (order_id,) = market.book.open_orders_of("owner")
    thief.script = [[Action.cancel(order_id)]]  # thief tries to cancel owner's order
    market.step()
    assert market.book.open_orders_of("owner") == [order_id]  # still there


def test_agent_can_cancel_its_own_order():
    a = _Scripted("a", [[Action.limit("sell", 1010, 5)], []])
    market = Market([a], seed=0)
    market.step()
    (order_id,) = market.book.open_orders_of("a")
    a.script = [[Action.cancel(order_id)]]
    market.step()
    assert market.book.open_orders_of("a") == []


def test_duplicate_agent_ids_are_rejected():
    with pytest.raises(ValueError):
        Market([NoiseTrader("x"), NoiseTrader("x")])


def test_noise_only_market_has_no_systematic_price_drift():
    """Regression test. An earlier version rounded the reference price down, which made the
    price fall steadily (about -75 ticks over 1500 steps). With unbiased noise the average
    final move across many seeds should be near zero (standard error is under 10 ticks)."""
    moves = []
    for seed in range(12):
        market = make_market(seed, n=25)
        market.run(1500)
        moves.append(market.history_arrays()["mid"][-1] - market.initial_price)
    assert abs(float(np.mean(moves))) < 30
