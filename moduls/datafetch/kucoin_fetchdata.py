import asyncio
import pandas as pd
from tardis_client import TardisClient, Channel
import os
from pathlib import Path

tardis_client = TardisClient()
os.makedirs("data/tardis_tickers", exist_ok=True)

column_mapping_kucoin = {
    'name': 'symbol',
    'price': 'last_price',
    'size': 'last_quantity',
    'bestBid': 'best_bid_price',
    'bestBidSize': 'best_bid_quantity',
    'bestAsk': 'best_ask_price',
    'bestAskSize': 'best_ask_quantity',
    'sequence': 'sequence'
}

async def replay(exchange: str, symbol: str, date: str):
    from_date = date
    to_date = (pd.to_datetime(date) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")

    messages = tardis_client.replay(
        exchange=exchange,
        from_date=from_date,
        to_date=to_date,
        filters=[Channel(name="market/ticker", symbols=[symbol])]
    )

    all_tickers = []
    async for _, message in messages:
        data = message.get("data")
        if isinstance(data, dict):
            if message.get("type") == "message" and message.get("topic") == f"/market/ticker:{symbol}":
                try:
                    timestamp = int(data.get("time"))
                    
                    data['timestamp'] = pd.to_datetime(timestamp, unit='ms')
                    data['name'] = message.get("topic").split(":")[-1]
                    # del data['time']
                    all_tickers.append(data)
                except (TypeError, ValueError) as e:
                    print(f"Invalid timestamp format for {symbol}: {data.get('time')}, error: {e}")
        elif isinstance(data, list):
            for item in data:
                if message.get("type") == "message" and message.get("topic") == f"/market/ticker:{symbol}":
                    try:
                        timestamp = int(item.get("time"))
                         # Convert ISO 8601 time to datetime
                        item['timestamp'] = pd.to_datetime(timestamp, unit='ms')
                        item['name'] = message.get("topic").split(":")[-1]
                        all_tickers.append(item)
                    except (TypeError, ValueError) as e:
                        print(f"Invalid timestamp format for {symbol}: {item.get('time')}, error: {e}")

    if not all_tickers:
        print(f"🍎No ticker data found for {symbol} on {exchange} for {date}")
        return pd.DataFrame()

    df = pd.DataFrame(all_tickers)
    df = df.rename(columns=column_mapping_kucoin)
    output_path = Path(f"data/tardis_tickers/{exchange}_{symbol}_{date}_ticker.csv")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    df.to_csv(output_path, index=False)
    print(f"🍏 Saved {len(df)} rows to {output_path}")
    return df