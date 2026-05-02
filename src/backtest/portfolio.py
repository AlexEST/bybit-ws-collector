from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd


@dataclass
class Position:
    side: int = 0
    quantity: float = 0.0
    entry_price: float = 0.0
    entry_time: pd.Timestamp | None = None
    entry_bar_index: int = -1
    stop_price: float | None = None
    high_watermark: float | None = None
    low_watermark: float | None = None
    max_seen_high: float | None = None
    min_seen_low: float | None = None
    entry_fee: float = 0.0
    funding_pnl: float = 0.0
    funding_events: int = 0
    break_even_armed: bool = False
    trade_id: int = 0
    metadata: dict[str, object] = field(default_factory=dict)

    @property
    def is_open(self) -> bool:
        return self.side != 0 and self.quantity > 0.0

    @property
    def side_name(self) -> str:
        if self.side > 0:
            return "long"
        if self.side < 0:
            return "short"
        return "flat"


@dataclass
class TradeRecord:
    trade_id: int
    side: str
    entry_time: pd.Timestamp
    exit_time: pd.Timestamp
    entry_price: float
    exit_price: float
    quantity: float
    gross_pnl: float
    net_pnl: float
    fees: float
    funding_pnl: float
    return_pct: float
    bars_held: int
    exit_reason: str


class Portfolio:
    def __init__(self, initial_cash: float) -> None:
        self.initial_cash = initial_cash
        self.cash = initial_cash
        self.position = Position()
        self.next_trade_id = 1

    def equity(self, mark_price: float) -> float:
        if not self.position.is_open:
            return self.cash
        unrealized = self.unrealized_pnl(mark_price)
        return self.cash + unrealized

    def unrealized_pnl(self, mark_price: float) -> float:
        if not self.position.is_open:
            return 0.0
        direction = 1.0 if self.position.side > 0 else -1.0
        return (mark_price - self.position.entry_price) * self.position.quantity * direction

    def exposure_notional(self, mark_price: float) -> float:
        if not self.position.is_open:
            return 0.0
        return abs(self.position.quantity * mark_price)

    def enter(
        self,
        side: int,
        quantity: float,
        fill_price: float,
        fee_paid: float,
        timestamp: pd.Timestamp,
        bar_index: int,
        initial_stop: float | None,
        metadata: dict[str, object] | None = None,
    ) -> None:
        self.cash -= fee_paid
        self.position = Position(
            side=side,
            quantity=quantity,
            entry_price=fill_price,
            entry_time=timestamp,
            entry_bar_index=bar_index,
            stop_price=initial_stop,
            high_watermark=fill_price if side > 0 else None,
            low_watermark=fill_price if side < 0 else None,
            max_seen_high=fill_price,
            min_seen_low=fill_price,
            entry_fee=fee_paid,
            funding_pnl=0.0,
            funding_events=0,
            break_even_armed=False,
            trade_id=self.next_trade_id,
            metadata=metadata or {},
        )
        self.next_trade_id += 1

    def apply_funding(self, timestamp: pd.Timestamp, funding_rate: float, mark_price: float) -> float:
        if not self.position.is_open:
            return 0.0
        signed_quantity = self.position.quantity if self.position.side > 0 else -self.position.quantity
        funding_multiplier = float(self.position.metadata.get("funding_multiplier", 1.0))
        cash_flow = -signed_quantity * mark_price * funding_rate * funding_multiplier
        self.cash += cash_flow
        self.position.funding_pnl += cash_flow
        self.position.funding_events += 1
        return cash_flow

    def update_long_stop(self, candidate_stop: float) -> None:
        if not self.position.is_open or self.position.side <= 0:
            return
        if self.position.stop_price is None:
            self.position.stop_price = candidate_stop
            return
        self.position.stop_price = max(self.position.stop_price, candidate_stop)

    def update_short_stop(self, candidate_stop: float) -> None:
        if not self.position.is_open or self.position.side >= 0:
            return
        if self.position.stop_price is None:
            self.position.stop_price = candidate_stop
            return
        self.position.stop_price = min(self.position.stop_price, candidate_stop)

    def exit(
        self,
        fill_price: float,
        fee_paid: float,
        timestamp: pd.Timestamp,
        bar_index: int,
        reason: str,
    ) -> TradeRecord:
        if not self.position.is_open or self.position.entry_time is None:
            raise RuntimeError("No open position to exit")

        direction = 1.0 if self.position.side > 0 else -1.0
        gross_pnl = (fill_price - self.position.entry_price) * self.position.quantity * direction
        total_fees = self.position.entry_fee + fee_paid
        net_pnl = gross_pnl - total_fees + self.position.funding_pnl
        self.cash += gross_pnl - fee_paid

        trade = TradeRecord(
            trade_id=self.position.trade_id,
            side=self.position.side_name,
            entry_time=self.position.entry_time,
            exit_time=timestamp,
            entry_price=self.position.entry_price,
            exit_price=fill_price,
            quantity=self.position.quantity,
            gross_pnl=gross_pnl,
            net_pnl=net_pnl,
            fees=total_fees,
            funding_pnl=self.position.funding_pnl,
            return_pct=(fill_price / self.position.entry_price - 1.0) * direction,
            bars_held=bar_index - self.position.entry_bar_index,
            exit_reason=reason,
        )
        self.position = Position()
        return trade
