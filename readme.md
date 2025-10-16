how to run
pip3 install -r requirements.txt
python3 Arbitrage_cal.py



🍏how the code works

1️⃣   first i set some coins for watch and i start getting their data for the specific day of 1st of oct 2025 while i have already made sure thy have common column (analyzed the data for a while)

2️⃣   next step is i merge the dataframe into one, for a time window, considering that its a test, i set the time window for 5 sec between buying and selling

3️⃣   next i look for cheaper buy price, and more expensive sell price

🟢  i did took another step and considered transferring fee, and purchase fee, to make it more closer to real world data

🟢  i also did consider the amount of buy in for a static price 

5️⃣   code will save the required 🔅🔅🔅data/tardis_tickers🔅🔅🔅 folder

🔔   after finding arbitrage oppertunities, it will save a CSV file in 🔅🔅🔅data/arbitrage🔅🔅🔅 folder



Bonus!
🍟How i found the coins:


first i extracted the ticker list from all exchenges, to find out the best oppertunities might be available on different exchenges
as a list below shows
it helps me to choose which exchenges to work on
if you run the coin_funder.py you will recieve some results in data/analyze, also receive a summary to help you find a better coin for trading

```

                exchange  num_tickers_based_on_pair_list
                 deribit         5662
                 gate-io         2648
           bybit-options         1966
                 binance         1565
            okex-options         1556
binance-european-options         1544
                ascendex         1348
                  kucoin         1314
                  kraken         1298
                  ...            ...
                  ...            ...
                  ...            ...
```

now continueing the analyze, we clean the token name to have shared names so it makes it closer to real world data
so later on we can count how many of coins are available on more exchanges 

by having this data we can calculate the distrobution of number of exchanges and recieve 3 batch of datas, it will show us 3 list
high trading coins, mid level trading coins, and low traiding coins
this data is valueable, cause arbitrage oppertunities are more available on 2 occasions, 

1-high trading volumes (since we have more chance of making trades)
2- stable coins, but low trading volumes (since there are not much market maker and market taker, we can have a bigger profit window) 


so after all the output is a json object like below which shows the coin names, and their exchanges to fetch the ticker data from
for simpicity i will use the high trading list of coins for my calculation, but if this BOT is online, it can find the best oppertunities based on market live data with no cost! cause it doesnt use any api keys

high trading_list: 
```
[
    {
        "coin_name": "ethusdt",
        "exchange": [
            "ascendex",
            "binance",
            "bitget"
        ],
        "symbol": [
            "ETH-USDT",
            "ETH/USDT",
            "ETHUSDT"
        ]
    },
    {
        "coin_name": "btcusdt",
        "exchange": [
            "ascendex",
            "binance",
            "bitget"
        ],
        "symbol": [
            "BTC-USDT",
            "BTC/USDT",
            "BTCUSDT"
        ]
    },
    {
        "coin_name": "xrpusdt",
        "exchange": [
            "ascendex",
            "binance",
            "bitget"
        ],
        "symbol": [
            "XRP-USDT",
            "XRP/USDT",
            "XRPUSDT"
        ]
    }
] 
```

low trading_list: 
```
[
    {
        "coin_name": "zentusdt",
        "exchange": [
            "bitget",
            "bybit",
            "bybit-spot"
        ],
        "symbol": [
            "ZENT-USDT",
            "ZENTUSDT",
            "ZENT_USDT"
        ]
    },
    {
        "coin_name": "zetausd",
        "exchange": [
            "bitstamp",
            "coinbase",
            "crypto-com"
        ],
        "symbol": [
            "ZETA-USD",
            "ZETA/USD",
            "ZETA_USD"
        ]
    },
    {
        "coin_name": "zrousd",
        "exchange": [
            "bitfinex",
            "coinbase",
            "crypto-com"
        ],
        "symbol": [
            "ZRO-USD",
            "ZRO/USD",
            "ZROUSD"
        ]
    }
]
```