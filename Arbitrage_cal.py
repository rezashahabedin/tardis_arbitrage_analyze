from moduls.datafetch import binance_fetchdata, coinbase_fetchdata, kucoin_fetchdata
import asyncio
import pandas as pd
from pathlib import Path
import os

fetchlist = {
    "binance": [
        "btcusdt", "ethusdt", "xrpusdt",
        "ltcusdt", "bchusdt", "adausdt", "dogeusdt", "vetusdt", "xlmusdt"
    ],
    "coinbase": [
        "BTC-USD", "ETH-USD", "XRP-USD",
        "LTC-USD", "BCH-USD", "ADA-USD", "DOGE-USD", "VET-USD", "XLM-USD"
    ],
    "kucoin": [
        "BTC-USDT", "ETH-USDT", "XRP-USDT",
        "LTC-USDT", "BCH-USDT", "ADA-USDT", "DOGE-USDT", "VET-USDT", "XLM-USDT"
    ]
}

TRANSFER_FEES = {
    'BTC': 1e-11,   
    'ETH': 1e-9,    
    'XRP': 1e-7,    
    'LTC': 1e-8,
    'BCH': 1e-8,
    'ADA': 1e-7,
    'DOGE': 1e-6,
    'VET': 1e-6,
    'XLM': 1e-6
}

SYMBOL_MAP = {
    'BTC': {'binance': 'BTCUSDT', 'coinbase': 'BTC-USD', 'kucoin': 'BTC-USDT'},
    'ETH': {'binance': 'ETHUSDT', 'coinbase': 'ETH-USD', 'kucoin': 'ETH-USDT'},
    'XRP': {'binance': 'XRPUSDT', 'coinbase': 'XRP-USD', 'kucoin': 'XRP-USDT'},
    'LTC': {'binance': 'LTCUSDT', 'coinbase': 'LTC-USD', 'kucoin': 'LTC-USDT'},
    'BCH': {'binance': 'BCHUSDT', 'coinbase': 'BCH-USD', 'kucoin': 'BCH-USDT'},
    'ADA': {'binance': 'ADAUSDT', 'coinbase': 'ADA-USD', 'kucoin': 'ADA-USDT'},
    'DOGE': {'binance': 'DOGEUSDT', 'coinbase': 'DOGE-USD', 'kucoin': 'DOGE-USDT'},
    'VET': {'binance': 'VETUSDT', 'coinbase': 'VET-USD', 'kucoin': 'VET-USDT'},
    'EOS': {'binance': 'EOSUSDT', 'coinbase': 'EOS-USD', 'kucoin': 'EOS-USDT'},
    'XLM': {'binance': 'XLMUSDT', 'coinbase': 'XLM-USD', 'kucoin': 'XLM-USDT'}
}


TRADING_FEE_PERCENT = 0.005 / 100  

TRADE_USD = 100  

def find_arbitrage_opportunities(coin, date="2025-10-01", time_window='60s'):
    data = {}
    exchanges = ['binance', 'coinbase', 'kucoin']

    # Load ticker data for all exchanges
    for exchange in exchanges:
        symbol = SYMBOL_MAP[coin][exchange]
        file_path = Path(f"data/tardis_tickers/{exchange}_{symbol}_{date}_ticker.csv")
        if file_path.exists():
            df = pd.read_csv(file_path, parse_dates=['timestamp'], date_format='%Y-%m-%d %H:%M:%S.%f')
            df['timestamp'] = (
                pd.to_datetime(df['timestamp'], format='%Y-%m-%d %H:%M:%S.%f', errors='coerce').dt.tz_localize(None)
            )
            df = df.dropna(subset=['timestamp', 'best_ask_price', 'best_bid_price'])

            if df['timestamp'].dtype != 'datetime64[ns]':
                print(f"Invalid timestamp dtype in {file_path}: {df['timestamp'].dtype}")
                continue
            data[exchange] = df
        else:
            print(f"Missing file: {file_path}")

    if len(data) < 2:
        print(f"Not enough data for {coin} arbitrage")
        return pd.DataFrame()

    opportunities = []

    for exchange1 in exchanges:
        if exchange1 not in data:
            continue
        df1 = data[exchange1]
        for exchange2 in exchanges:
            if exchange2 not in data or exchange2 == exchange1:
                continue

            df2 = data[exchange2]
            df1_sorted = df1.sort_values('timestamp')
            df2_sorted = df2.sort_values('timestamp')
            #merge dataframes with regards to timewindow
            merged = pd.merge_asof(
                df1_sorted,
                df2_sorted,
                on='timestamp',
                tolerance=pd.Timedelta(time_window),
                direction='nearest',
                suffixes=(f'_{exchange1}', f'_{exchange2}')
            )

            merged = merged.dropna(subset=[
                f'best_ask_price_{exchange1}', f'best_ask_price_{exchange2}',
                f'best_bid_price_{exchange1}', f'best_bid_price_{exchange2}'
            ])

            for _, row in merged.iterrows():
                # Determine buy/sell sides with regards to best_ask_price and best_bid_price
                buy_price = min(row[f'best_ask_price_{exchange1}'], row[f'best_ask_price_{exchange2}'])
                sell_price = max(row[f'best_bid_price_{exchange1}'], row[f'best_bid_price_{exchange2}'])
                buy_exchange = exchange1 if row[f'best_ask_price_{exchange1}'] <= row[f'best_ask_price_{exchange2}'] else exchange2
                sell_exchange = exchange1 if row[f'best_bid_price_{exchange1}'] >= row[f'best_bid_price_{exchange2}'] else exchange2

                if buy_price >= sell_price:
                    continue

                trade_amount = TRADE_USD / buy_price

                # calculate fees
                transfer_fee = buy_price * trade_amount * TRANSFER_FEES[coin]
                trading_fee_buy = buy_price * trade_amount * TRADING_FEE_PERCENT
                trading_fee_sell = sell_price * trade_amount * TRADING_FEE_PERCENT
                total_fees = transfer_fee + trading_fee_buy + trading_fee_sell

                profit = (sell_price - buy_price) * trade_amount - total_fees

                if profit > 0:
                    opportunities.append({
                        'timestamp': row['timestamp'],
                        'coin': coin,
                        'buy_exchange': buy_exchange,
                        'buy_price': buy_price,
                        'sell_exchange': sell_exchange,
                        'sell_price': sell_price,
                        'transfer_fee': transfer_fee,
                        'trading_fee': trading_fee_buy + trading_fee_sell,
                        'profit': profit
                    })

    if not opportunities:
        print(f"No arbitrage opportunities for {coin} on {date}")
        return pd.DataFrame()

    df_opportunities = pd.DataFrame(opportunities)
    output_path = Path(f"data/arbitrage/{coin}_{date}_arbitrage.csv")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df_opportunities.to_csv(output_path, index=False)
    print(f"Saved {len(df_opportunities)} arbitrage opportunities to {output_path}")
    return df_opportunities


if __name__ == "__main__":
    date = "2025-10-01"
    tasks = []
    #fetch requiered data
    # Loop through all exchanges and symbols, and only fetch missing files
    for exchange, symbols in fetchlist.items():
        for symbol in symbols:
            file_path = Path(f"data/tardis_tickers/{exchange}_{symbol}_{date}_ticker.csv")
            if not file_path.exists():
                tasks.append((exchange, symbol))

    if tasks:
        print(f"Fetching {len(tasks)} missing data files...")
        
        async def fetch_missing():
            for exchange, symbol in tasks:
                if exchange == "binance":
                    df = await binance_fetchdata.replay(exchange=exchange, symbol=symbol, date=date)
                elif exchange == "coinbase":
                    df = await coinbase_fetchdata.replay(exchange=exchange, symbol=symbol, date=date)
                elif exchange == "kucoin":
                    df = await kucoin_fetchdata.replay(exchange=exchange, symbol=symbol, date=date)
                print(f"Fetched {exchange} {symbol}: {len(df)} rows")

        asyncio.run(fetch_missing())
    else:
        print("All data already available")


    coins = ['ETH', 'LTC', 'BCH', 'ADA', 'DOGE', 'VET', 'XLM']
    # coins = ['LTC', 'BCH', 'ADA', 'DOGE']
    for coin in coins:
        find_arbitrage_opportunities(coin)
