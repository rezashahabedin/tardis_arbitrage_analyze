import asyncio
import pandas as pd
from tardis_client import TardisClient, Channel
import os
from pathlib import Path

tardis_client = TardisClient()
os.makedirs("data", exist_ok=True)

# Column name mapping
column_mapping_binance = {
    's': 'symbol',
    'c': 'last_price',
    'Q': 'last_quantity',
    'b': 'best_bid_price',
    'B': 'best_bid_quantity',
    'a': 'best_ask_price',
    'A': 'best_ask_quantity',
    'v': 'volume_24h',
    'o': 'open_price_24h',
    'h': 'high_price_24h',
    'l': 'low_price_24h',
    'E': 'timestamp',
    'L': 'trade_id'
}

async def replay(exchange: str, symbol: str, date: str):
    from_date = date
    to_date = (pd.to_datetime(date) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")

    messages = tardis_client.replay(
        exchange=exchange,
        from_date=from_date,
        to_date=to_date,
        filters=[Channel(name="ticker", symbols=[symbol])]
    )

    all_tickers = []
    async for _, message in messages:
        data = message.get("data")
        if isinstance(data, dict):

            if data.get("s") == symbol.upper():
                timestamp = int(data.get("E"))
                 # Convert ISO 8601 time to datetime
                timestamp = timestamp / 1000
                data['timestamp'] = pd.to_datetime(timestamp, unit='ms')
                all_tickers.append(data)


    if not all_tickers:
        print(f"🍎No ticker data found for {symbol} on {exchange} for {date}")
        return pd.DataFrame()

    df = pd.DataFrame(all_tickers)
    df = df.rename(columns=column_mapping_binance)
    
    output_path = Path(f"data/tardis_tickers/{exchange}_{symbol}_{date}_ticker.csv")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    df.to_csv(output_path, index=False)
    print(f"🍏 Saved {len(df)} rows to {output_path}")
    return df

