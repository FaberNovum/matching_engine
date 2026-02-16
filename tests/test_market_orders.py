from collections import deque

from matching_engine import MatchingEngine, Order, OrderBook


def build_engine():
    try:
        return MatchingEngine(threaded=False)
    except Exception:
        engine = MatchingEngine.__new__(MatchingEngine)
        engine.queue = deque()
        engine.orderbook = OrderBook()
        engine.trades = deque()
        engine.threaded = False
        return engine


def make_order(order_type, side, price, quantity):
    return Order(order_type, side, price, quantity)


def seed_order_book(engine, bids=None, asks=None):
    bids = bids or []
    asks = asks or []
    for price, quantity in bids:
        engine.orderbook.bids.add(make_order("limit", "buy", price, quantity))
    for price, quantity in asks:
        engine.orderbook.asks.add(make_order("limit", "sell", price, quantity))


def order_levels(orders):
    levels = []
    for order in orders:
        if levels and levels[-1][0] == order.price:
            levels[-1] = (order.price, levels[-1][1] + order.quantity)
        else:
            levels.append((order.price, order.quantity))
    return levels


def assert_trades(trades, expected):
    actual = [(trade.price, trade.quantity) for trade in trades]
    assert actual == expected


def assert_levels(orderbook, bids=None, asks=None):
    if bids is not None:
        assert order_levels(orderbook.bids) == bids
    if asks is not None:
        assert order_levels(orderbook.asks) == asks


def test_market_buy_consumes_best_asks_until_filled():
    engine = build_engine()
    seed_order_book(engine, bids=[(99, 5)], asks=[(101, 2), (102, 3), (105, 1)])

    engine.process(make_order("market", "buy", float("inf"), 4))

    assert_trades(engine.get_trades(), [(101, 2), (102, 2)])
    assert_levels(engine.orderbook, bids=[(99, 5)], asks=[(102, 1), (105, 1)])


def test_market_sell_consumes_best_bids_until_book_empty():
    engine = build_engine()
    seed_order_book(engine, bids=[(100, 2), (99, 1)], asks=[(101, 4)])

    engine.process(make_order("market", "sell", 0, 5))

    assert_trades(engine.get_trades(), [(100, 2), (99, 1)])
    assert_levels(engine.orderbook, bids=[], asks=[(101, 4)])


def test_market_buy_with_empty_book_does_not_rest():
    engine = build_engine()
    seed_order_book(engine, bids=[(99, 2)], asks=[])

    engine.process(make_order("market", "buy", float("inf"), 3))

    assert_trades(engine.get_trades(), [])
    assert_levels(engine.orderbook, bids=[(99, 2)], asks=[])
