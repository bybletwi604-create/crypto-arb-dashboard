import time
import random
import asyncio

BINANCE_FEE = 0.001
COINBASE_FEE = 0.006

# Realistic base prices — updated to current market levels
_state = {
    "BTC": {"binance": 105000.0, "coinbase": 105000.0},
    "ETH": {"binance": 3800.0,   "coinbase": 3800.0},
}

def _walk(price: float, max_step: float) -> float:
    return round(price + random.uniform(-max_step, max_step), 2)

async def get_prices() -> dict:
    await asyncio.sleep(0.01)

    for asset, step in [("BTC", 80.0), ("ETH", 3.0)]:
        _state[asset]["binance"]  = _walk(_state[asset]["binance"],  step)
        _state[asset]["coinbase"] = _walk(_state[asset]["coinbase"],  step * 1.1)

    def calc_signal(binance_price: float, coinbase_price: float, asset: str) -> dict:
        spread         = coinbase_price - binance_price
        spread_pct     = (spread / binance_price) * 100
        buy_cost       = binance_price * (1 + BINANCE_FEE)
        sell_revenue   = coinbase_price * (1 - COINBASE_FEE)
        net_profit     = sell_revenue - buy_cost
        net_profit_pct = (net_profit / buy_cost) * 100

        return {
            "asset": asset,
            "binance_price": round(binance_price, 2),
            "coinbase_price": round(coinbase_price, 2),
            "spread": round(spread, 2),
            "spread_pct": round(spread_pct, 4),
            "net_profit_per_unit": round(net_profit, 2),
            "net_profit_pct": round(net_profit_pct, 4),
            "signal": net_profit > 0,
            "timestamp": int(time.time() * 1000)
        }

    return {
        "BTC": calc_signal(_state["BTC"]["binance"], _state["BTC"]["coinbase"], "BTC"),
        "ETH": calc_signal(_state["ETH"]["binance"], _state["ETH"]["coinbase"], "ETH"),
    }