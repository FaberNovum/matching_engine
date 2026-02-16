from collections import deque

from matching_engine import MatchingEngine, Order


class FakeOrderBook:
    def __init__(self, bids=None, asks=None):
        self.bids = list(bids or [])
        self.asks = list(asks or [])

    def best_bid(self):
        if not self.bids:
            return float("-inf")
        return max(order.price for order in self.bids)

    def best_ask(self):
        if not self.asks:
            return float("inf")
        return min(order.price for order in self.asks)

    def add(self, order):
        if order.side == "buy":
            self.bids.append(order)
            self.bids.sort(key=lambda bid: -bid.price)
        elif order.side == "sell":
            self.asks.append(order)
            self.asks.sort(key=lambda ask: ask.price)

    def remove(self, order):
        if order in self.bids:
            self.bids.remove(order)
        if order in self.asks:
            self.asks.remove(order)


def build_engine(bids=None, asks=None):
    engine = MatchingEngine.__new__(MatchingEngine)
    engine.orderbook = FakeOrderBook(bids=bids, asks=asks)
    engine.trades = deque()
    engine.queue = deque()
    engine.threaded = False
    return engine


def trades_as_tuples(engine):
    return [(trade.price, trade.quantity) for trade in engine.get_trades()]


def levels_as_tuples(orders):
    return [(order.price, order.quantity) for order in orders]


def test_buy_limit_crosses_spread_and_partially_consumes_ask():
    asks = [Order("limit", "sell", 100, 2), Order("limit", "sell", 101, 3)]
    engine = build_engine(asks=asks)

    engine.match(Order("limit", "buy", 101, 4))

    assert trades_as_tuples(engine) == [(100, 2), (101, 2)]
    assert levels_as_tuples(engine.orderbook.asks) == [(101, 1)]
    assert levels_as_tuples(engine.orderbook.bids) == []


def test_sell_limit_crosses_spread_and_partially_consumes_bid():
    bids = [Order("limit", "buy", 99, 1), Order("limit", "buy", 98, 2)]
    engine = build_engine(bids=bids)

    engine.match(Order("limit", "sell", 98, 2))

    assert trades_as_tuples(engine) == [(99, 1), (98, 1)]
    assert levels_as_tuples(engine.orderbook.bids) == [(98, 1)]
    assert levels_as_tuples(engine.orderbook.asks) == []


def test_limit_order_does_not_cross_spread_adds_to_book():
    bids = [Order("limit", "buy", 99, 2)]
    asks = [Order("limit", "sell", 101, 1)]
    engine = build_engine(bids=bids, asks=asks)

    engine.match(Order("limit", "buy", 100, 3))

    assert trades_as_tuples(engine) == []
    assert levels_as_tuples(engine.orderbook.bids) == [(100, 3), (99, 2)]
    assert levels_as_tuples(engine.orderbook.asks) == [(101, 1)]
