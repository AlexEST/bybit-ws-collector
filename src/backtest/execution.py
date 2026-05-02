from __future__ import annotations

import math


def apply_slippage(price: float, side: str, slippage_bps: float) -> float:
    direction = 1.0 if side == "buy" else -1.0
    return price * (1.0 + direction * slippage_bps / 10_000.0)


def round_price(price: float, tick_size: float, side: str) -> float:
    if tick_size <= 0:
        return round(price, 10)
    scaled = price / tick_size
    rounded = math.ceil(scaled) if side == "buy" else math.floor(scaled)
    return round(rounded * tick_size, 10)


def round_quantity(quantity: float, step_size: float) -> float:
    if step_size <= 0:
        return round(quantity, 10)
    scaled = quantity / step_size
    rounded = math.floor(scaled)
    return round(max(rounded * step_size, 0.0), 10)


def fee_amount(notional: float, fee_rate: float) -> float:
    return abs(notional) * fee_rate


def stop_entry_fill_price(
    side: str,
    stop_price: float,
    bar_open: float,
    bar_high: float,
    bar_low: float,
    tick_size: float,
    slippage_bps: float,
) -> float | None:
    if side == "buy":
        if bar_high < stop_price:
            return None
        trigger_price = max(stop_price, bar_open)
    else:
        if bar_low > stop_price:
            return None
        trigger_price = min(stop_price, bar_open)
    slipped = apply_slippage(trigger_price, side, slippage_bps)
    return round_price(slipped, tick_size=tick_size, side=side)


def stop_exit_fill_price(
    position_side: str,
    stop_price: float,
    bar_open: float,
    bar_high: float,
    bar_low: float,
    tick_size: float,
    slippage_bps: float,
    stop_extra_slippage_bps: float = 0.0,
) -> float | None:
    effective_slippage = slippage_bps + max(float(stop_extra_slippage_bps), 0.0)
    if position_side == "long":
        if bar_low > stop_price:
            return None
        trigger_price = min(stop_price, bar_open)
        slipped = apply_slippage(trigger_price, side="sell", slippage_bps=effective_slippage)
        return round_price(slipped, tick_size=tick_size, side="sell")

    if bar_high < stop_price:
        return None
    trigger_price = max(stop_price, bar_open)
    slipped = apply_slippage(trigger_price, side="buy", slippage_bps=effective_slippage)
    return round_price(slipped, tick_size=tick_size, side="buy")


def close_fill_price(price: float, side: str, tick_size: float, slippage_bps: float) -> float:
    slipped = apply_slippage(price, side=side, slippage_bps=slippage_bps)
    return round_price(slipped, tick_size=tick_size, side=side)
