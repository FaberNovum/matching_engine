from __future__ import annotations

from typing import Iterable, List, Sequence, Tuple, Union

from matching_engine import Order, OrderBook, Trade

LevelSpec = Tuple[float, float]
OrderSpec = Union[Order, LevelSpec]


def make_order(
    side: str,
    price: float,
    quantity: float,
    order_type: str = "limit",
) -> Order:
    return Order(order_type, side, price, quantity)


def seed_order_book(
    bids: Iterable[OrderSpec] | None = None,
    asks: Iterable[OrderSpec] | None = None,
) -> OrderBook:
    bid_orders = _coerce_orders("buy", bids or [])
    ask_orders = _coerce_orders("sell", asks or [])
    return OrderBook(bids=bid_orders, asks=ask_orders)


def assert_trades(trades: Sequence[Trade], expected: Sequence[LevelSpec]) -> None:
    actual = [(trade.price, trade.quantity) for trade in trades]
    assert actual == list(expected)


def assert_levels(
    order_book: OrderBook,
    bids: Sequence[LevelSpec] | None = None,
    asks: Sequence[LevelSpec] | None = None,
) -> None:
    if bids is not None:
        assert _levels(order_book.bids) == list(bids)
    if asks is not None:
        assert _levels(order_book.asks) == list(asks)


def _coerce_orders(side: str, specs: Iterable[OrderSpec]) -> List[Order]:
    orders: List[Order] = []
    for spec in specs:
        if isinstance(spec, Order):
            orders.append(spec)
            continue
        price, quantity = spec
        orders.append(make_order(side, price, quantity))
    return orders


def _levels(orders: Sequence[Order]) -> List[LevelSpec]:
    return [(order.price, order.quantity) for order in orders]
