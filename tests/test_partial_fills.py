from collections import deque

from matching_engine import MatchingEngine, Order


class StubOrderBook:
    def __init__(self, bids=None, asks=None):
        self.bids = list(bids or [])
        self.asks = list(asks or [])
        self._sort_books()

    def _sort_books(self):
        self.bids.sort(key=lambda order: order.price, reverse=True)
        self.asks.sort(key=lambda order: order.price)

    def best_bid(self):
        return self.bids[0].price

    def best_ask(self):
        return self.asks[0].price

    def add(self, order):
        if order.side == "buy":
            self.bids.append(order)
        elif order.side == "sell":
            self.asks.append(order)
        self._sort_books()

    def remove(self, order):
        if order.side == "buy":
            self.bids.remove(order)
        elif order.side == "sell":
            self.asks.remove(order)


def make_order(side, price, quantity, order_type="limit"):
    return Order(order_type, side, price, quantity)


def make_engine(orderbook):
    engine = MatchingEngine.__new__(MatchingEngine)
    engine.queue = deque()
    engine.orderbook = orderbook
    engine.trades = deque()
    engine.threaded = False
    return engine


def assert_trades(trades, expected):
    assert len(trades) == len(expected)
    for trade, (price, quantity) in zip(trades, expected):
        assert trade.price == price
        assert trade.quantity == quantity


def assert_levels(orderbook, expected_bids, expected_asks):
    assert [(order.price, order.quantity) for order in orderbook.bids] == expected_bids
    assert [(order.price, order.quantity) for order in orderbook.asks] == expected_asks


def test_buy_partial_fill_across_multiple_ask_levels():
    asks = [
        make_order("sell", 100, 2),
        make_order("sell", 101, 3),
        make_order("sell", 102, 5),
    ]
    orderbook = StubOrderBook(asks=asks)
    engine = make_engine(orderbook)

    engine.match(make_order("buy", 102, 6))

    assert_trades(list(engine.trades), [(100, 2), (101, 3), (102, 1)])
    assert_levels(orderbook, [], [(102, 4)])


def test_sell_partial_fill_on_single_bid_level():
    bids = [make_order("buy", 100, 10)]
    orderbook = StubOrderBook(bids=bids)
    engine = make_engine(orderbook)

    engine.match(make_order("sell", 99, 3))

    assert_trades(list(engine.trades), [(100, 3)])
    assert_levels(orderbook, [(100, 7)], [])
