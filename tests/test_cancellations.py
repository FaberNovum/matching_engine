import matching_engine as me


def build_order(side, price, quantity):
    order = me.Order("limit", side, price, quantity)
    setattr(order, "direction", side)
    return order


def build_engine_with_book(bids, asks):
    setattr(me, "Orderbook", me.OrderBook)
    engine = me.MatchingEngine(threaded=False)
    engine.orderbook = me.OrderBook(bids=bids, asks=asks)
    return engine


def test_cancel_bid_removes_order_and_no_trades():
    bid = build_order("buy", 100, 5)
    ask = build_order("sell", 110, 6)
    engine = build_engine_with_book([bid], [ask])

    engine.orderbook.remove(bid)

    assert bid not in engine.orderbook.bids
    assert ask in engine.orderbook.asks
    assert list(engine.trades) == []


def test_cancel_ask_removes_order_and_no_trades():
    bid = build_order("buy", 99, 7)
    ask = build_order("sell", 111, 4)
    engine = build_engine_with_book([bid], [ask])

    engine.orderbook.remove(ask)

    assert ask not in engine.orderbook.asks
    assert bid in engine.orderbook.bids
    assert list(engine.trades) == []


def test_cancel_one_bid_keeps_other_orders_intact():
    bid_one = build_order("buy", 101, 3)
    bid_two = build_order("buy", 100, 2)
    ask = build_order("sell", 109, 5)
    engine = build_engine_with_book([bid_one, bid_two], [ask])

    engine.orderbook.remove(bid_one)

    assert bid_one not in engine.orderbook.bids
    assert bid_two in engine.orderbook.bids
    assert ask in engine.orderbook.asks
    assert list(engine.trades) == []
