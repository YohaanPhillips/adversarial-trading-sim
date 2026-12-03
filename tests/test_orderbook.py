"""Matching rules: price priority, time priority, maker price, partial fills, cancels."""
import random

import pytest

from sim.orderbook import OrderBook


def test_limit_order_rests_when_it_does_not_cross():
    book = OrderBook()
    _, trades = book.submit_limit("a", "buy", 99, 5)
    _, trades2 = book.submit_limit("b", "sell", 101, 5)
    assert trades == [] and trades2 == []
    assert book.best_bid() == 99 and book.best_ask() == 101
    assert book.spread() == 2 and book.mid() == 100


def test_price_priority_buyer_hits_lowest_ask_first():
    book = OrderBook()
    book.submit_limit("s1", "sell", 102, 5)
    book.submit_limit("s2", "sell", 101, 5)
    _, trades = book.submit_limit("b", "buy", 105, 3)
    assert len(trades) == 1
    assert trades[0].seller_id == "s2" and trades[0].price == 101


def test_price_priority_seller_hits_highest_bid_first():
    book = OrderBook()
    book.submit_limit("b1", "buy", 98, 5)
    book.submit_limit("b2", "buy", 99, 5)
    _, trades = book.submit_limit("s", "sell", 95, 3)
    assert trades[0].buyer_id == "b2" and trades[0].price == 99


def test_time_priority_earlier_order_at_same_price_fills_first():
    book = OrderBook()
    book.submit_limit("first", "sell", 101, 4)
    book.submit_limit("second", "sell", 101, 4)
    _, trades = book.submit_limit("b", "buy", 101, 4)
    assert [t.seller_id for t in trades] == ["first"]
    _, trades = book.submit_limit("b", "buy", 101, 4)
    assert [t.seller_id for t in trades] == ["second"]


def test_trade_happens_at_the_resting_orders_price():
    book = OrderBook()
    book.submit_limit("s", "sell", 100, 5)
    _, trades = book.submit_limit("b", "buy", 110, 5)  # willing to pay 110, pays 100
    assert trades[0].price == 100


def test_partial_fill_then_remainder_rests():
    book = OrderBook()
    book.submit_limit("s", "sell", 100, 3)
    order_id, trades = book.submit_limit("b", "buy", 100, 5)
    assert sum(t.qty for t in trades) == 3
    assert book.best_bid() == 100 and book.best_ask() is None
    assert book.get_order(order_id).qty == 2


def test_market_order_sweeps_several_price_levels():
    book = OrderBook()
    book.submit_limit("s1", "sell", 100, 2)
    book.submit_limit("s2", "sell", 101, 2)
    book.submit_limit("s3", "sell", 103, 5)
    _, trades = book.submit_market("b", "buy", 5)
    assert [(t.price, t.qty) for t in trades] == [(100, 2), (101, 2), (103, 1)]
    assert book.best_ask() == 103
    assert book.depth("sell") == ((103, 4),)


def test_market_order_on_empty_book_does_nothing_and_never_rests():
    book = OrderBook()
    order_id, trades = book.submit_market("b", "buy", 5)
    assert trades == []
    assert book.best_bid() is None and book.best_ask() is None
    assert book.get_order(order_id) is None


def test_cancelled_order_never_fills():
    book = OrderBook()
    order_id, _ = book.submit_limit("s", "sell", 100, 5)
    assert book.cancel(order_id) is True
    assert book.best_ask() is None
    _, trades = book.submit_market("b", "buy", 5)
    assert trades == []


def test_cancel_unknown_filled_or_repeated_returns_false():
    book = OrderBook()
    assert book.cancel(999) is False
    order_id, _ = book.submit_limit("s", "sell", 100, 5)
    book.submit_market("b", "buy", 5)  # fully fills the resting order
    assert book.cancel(order_id) is False
    order_id2, _ = book.submit_limit("s", "sell", 100, 5)
    assert book.cancel(order_id2) is True
    assert book.cancel(order_id2) is False


def test_cancel_keeps_other_orders_at_same_price():
    book = OrderBook()
    id1, _ = book.submit_limit("s1", "sell", 100, 2)
    book.submit_limit("s2", "sell", 100, 3)
    book.cancel(id1)
    assert book.depth("sell") == ((100, 3),)
    _, trades = book.submit_market("b", "buy", 3)
    assert [t.seller_id for t in trades] == ["s2"]


def test_open_orders_of_tracks_resting_orders_only():
    book = OrderBook()
    id1, _ = book.submit_limit("s", "sell", 100, 2)
    id2, _ = book.submit_limit("s", "sell", 101, 2)
    assert book.open_orders_of("s") == [id1, id2]
    book.submit_market("b", "buy", 2)  # fills id1
    assert book.open_orders_of("s") == [id2]


@pytest.mark.parametrize("bad", [0, -1, 2.5])
def test_bad_quantity_is_rejected(bad):
    with pytest.raises(ValueError):
        OrderBook().submit_limit("a", "buy", 100, bad)


def test_bad_side_and_price_are_rejected():
    with pytest.raises(ValueError):
        OrderBook().submit_limit("a", "hold", 100, 1)
    with pytest.raises(ValueError):
        OrderBook().submit_limit("a", "buy", 0, 1)


@pytest.mark.parametrize("seed", range(20))
def test_book_never_crossed_under_random_operations(seed):
    rng = random.Random(seed)
    book = OrderBook()
    live = []
    for _ in range(500):
        action = rng.choice(["limit", "limit", "market", "cancel"])
        side = rng.choice(["buy", "sell"])
        if action == "limit":
            oid, _ = book.submit_limit("t%d" % rng.randint(0, 4), side, rng.randint(90, 110), rng.randint(1, 5))
            live.append(oid)
        elif action == "market":
            book.submit_market("t%d" % rng.randint(0, 4), side, rng.randint(1, 8))
        elif live:
            book.cancel(live.pop(rng.randrange(len(live))))
        assert not book.is_crossed()
