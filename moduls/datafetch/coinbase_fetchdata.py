import asyncio
import pandas as pd
from tardis_client import TardisClient, Channel
import os
from pathlib import Path

tardis_client = TardisClient()
os.makedirs("data/tardis_tickers", exist_ok=True)

column_mapping_coinbase = {
    'product_id': 'symbol',
    'price': 'last_price',
    'last_size': 'last_quantity',
    'best_bid': 'best_bid_price',
    'best_bid_size': 'best_bid_quantity',
    'best_ask': 'best_ask_price',
    'best_ask_size': 'best_ask_quantity',
    'volume_24h': 'volume_24h',
    'open_24h': 'open_price_24h',
    'high_24h': 'high_price_24h',
    'low_24h': 'low_price_24h',
    'trade_id': 'trade_id',
    'sequence': 'sequence' 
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
        data = message
        if isinstance(data, dict):
            if data.get("type") == "ticker" and data.get("product_id") == symbol:
                try:
                    # Convert ISO 8601 time to datetime

                    timestamp = int(pd.to_datetime(data['time']).timestamp() * 1000)
                    data['timestamp'] = pd.to_datetime(timestamp, unit='ms')
                    del data['time']  # Remove original time
                    all_tickers.append(data)
                except (TypeError, ValueError) as e:
                    print(f"Invalid timestamp format for {symbol}: {data.get('time')}, error: {e}")
        elif isinstance(data, list):
            for item in data:
                if item.get("type") == "ticker" and item.get("product_id") == symbol:
                    try:
                        timestamp = int(pd.to_datetime(item['time']).timestamp() * 1000)
                        item['timestamp'] = pd.to_datetime(timestamp, unit='ms')
                        del item['time']
                        all_tickers.append(item)
                    except (TypeError, ValueError) as e:
                        print(f"Invalid timestamp format for {symbol}: {item.get('time')}, error: {e}")

    if not all_tickers:
        print(f"🍎No ticker data found for {symbol} on {exchange} for {date}")
        return pd.DataFrame()

    df = pd.DataFrame(all_tickers)
    df = df.rename(columns=column_mapping_coinbase)
    output_path = Path(f"data/tardis_tickers/{exchange}_{symbol}_{date}_ticker.csv")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    df.to_csv(output_path, index=False)
    print(f"🍏 Saved {len(df)} rows to {output_path}")
    return df