import warnings
warnings.filterwarnings("ignore")
import pandas as pd
import numpy as np
import json
from pathlib import Path

def run(df):
    # Ensure required columns exist
    if not all(col in df.columns for col in ['shared_name', 'exchanges', 'num_exchanges']):
        print("Error: CSV must contain 'shared_name', 'exchanges', and 'num_exchanges' columns.")
        exit(1)

    # Calculate distribution statistics
    num_exchanges = df['num_exchanges']
    stats = {
        'count': len(num_exchanges),
        'mean': num_exchanges.mean(),

        'median': np.median(num_exchanges.unique()),
        'std': np.std(num_exchanges.unique()),
        'min': num_exchanges.min(),
        'max': num_exchanges.max(),
        'q1': np.quantile(num_exchanges.unique(), 0.25),  # Q1 of unique values
        'q3': np.quantile(num_exchanges.unique(), 0.75),  # Q3 of unique values
        'p90': np.quantile(num_exchanges, 0.90)  # P90 on full data for context
    }
    # Define thresholds for batches
    if stats['q1'] == stats['q3'] or stats['max'] <= 2:
        # Highly skewed or low-variance data: use fixed thresholds
        low_threshold = 1
        high_threshold = stats['mean'] if stats['max'] > 3 else stats['max'] - 1
        if high_threshold <= low_threshold:
            high_threshold = low_threshold + 1
    else:
        # Use quartiles or percentile for more varied data
        low_threshold = max(1, stats['q1'])
        high_threshold = max(stats['q3'], stats['p90'], 3)  # Ensure high is at least 3

    # Ensure unique bins
    bins = [0, low_threshold, high_threshold, float('inf')]
    if len(set(bins)) < len(bins):
        # Remove duplicates and adjust
        bins = [0, 1, max(2, stats['max'] - 1), float('inf')]
        print(f"Warning: Adjusted bins to {bins} due to duplicate edges.")

    # Categorize into batches
    df['batch'] = pd.cut(
        df['num_exchanges'],
        bins=bins,
        labels=['low', 'mid', 'high'],
        include_lowest=True,
        duplicates='drop'  # Drop duplicate bins if any remain
    )

    # Split into batch DataFrames
    low_volume = df[df['batch'] == 'low'][['shared_name', 'exchanges', 'num_exchanges','ticker']]
    mid_volume = df[df['batch'] == 'mid'][['shared_name', 'exchanges', 'num_exchanges','ticker']]
    high_volume = df[df['batch'] == 'high'][['shared_name', 'exchanges', 'num_exchanges','ticker']]

    # Save to separate CSVs
    output_csv = Path("data/analyze/low_volume_coins.csv")

    # Ensure the parent directory exists
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    low_volume.to_csv('data/analyze/low_volume_coins.csv', index=False)
    mid_volume.to_csv('data/analyze/mid_volume_coins.csv', index=False)
    high_volume.to_csv('data/analyze/high_volume_coins.csv', index=False)

    # Print summary
    print("Distribution Summary:")
    print(f"Total coins: {stats['count']}")
    print(f"Mean exchanges per coin: {stats['mean']:.2f}")
    print(f"Median exchanges per coin: {stats['median']:.2f}")
    print(f"Standard deviation: {stats['std']:.2f}")
    print(f"Min exchanges: {stats['min']}")
    print(f"Max exchanges: {stats['max']}")
    print(f"Q1 (25th percentile): {stats['q1']:.2f}")
    print(f"Q3 (75th percentile): {stats['q3']:.2f}")
    print(f"P90 (90th percentile): {stats['p90']:.2f}")
    print(f"\nBatch Thresholds:")
    print(f"Low volume: num_exchanges <= {bins[1]}")
    print(f"Mid volume: {bins[1]} < num_exchanges <= {bins[2]}")
    print(f"High volume: num_exchanges > {bins[2]}")
    print(f"\nBatch Sizes:")
    print(f"Low volume: {len(low_volume)} coins")
    print(f"Mid volume: {len(mid_volume)} coins")
    print(f"High volume: {len(high_volume)} coins\n\n")


    high_volume.reset_index(drop=True, inplace=True)
    mid_volume.reset_index(drop=True, inplace=True)
    high_trade_coin_names = high_volume.loc[0:2,"shared_name"].to_list()
    high_trade_coin_names_real_symbol = high_volume.loc[0:2,"ticker"].to_list()
    high_volume_exchanges = high_volume.loc[0:2,"exchanges"].to_list()
    high_trade_required_list = []
    for (coin_name,real_symbol), (i,data) in zip(zip(high_trade_coin_names,high_trade_coin_names_real_symbol),enumerate(high_volume_exchanges)):
        high_volume_exchanges[i] = data.split(",")[:3]
        high_trade_coin_names_real_symbol[i] = high_trade_coin_names_real_symbol[i].split(",")[:3]
        high_volume_dict = {}
        high_volume_dict['coin_name']=coin_name
        high_volume_dict["exchange"]=high_volume_exchanges[i]
        high_volume_dict["symbol"]=high_trade_coin_names_real_symbol[i]
        high_trade_required_list.append(high_volume_dict
                                        )
    print("high trading_list: ")
    print(json.dumps(high_trade_required_list,indent=4),"\n")

    three_last_index = len(mid_volume)-3
    end_index = len(mid_volume)
    mid_trade_coin_names=mid_volume.loc[three_last_index:end_index,"shared_name"].to_list()
    mid_trade_coin_names_real_symbol=mid_volume.loc[three_last_index:end_index,"ticker"].to_list()
    mid_volume_exchenges = mid_volume.loc[three_last_index:end_index,"exchanges"].to_list()
    mid_trade_required_list = []

    for (coin_name,real_symbol), (i,data) in zip(zip(mid_trade_coin_names,mid_trade_coin_names_real_symbol),enumerate(mid_volume_exchenges)):
        mid_volume_exchenges[i] = data.split(",")[:3]
        mid_trade_coin_names_real_symbol[i] = mid_trade_coin_names_real_symbol[i].split(",")[:3]
        low_volume_dict = {}
        low_volume_dict["coin_name"]=coin_name
        low_volume_dict["exchange"]=mid_volume_exchenges[i]
        low_volume_dict["symbol"]=mid_trade_coin_names_real_symbol[i]
        mid_trade_required_list.append(low_volume_dict)
    print("low trading_list: ")
    print(json.dumps(mid_trade_required_list,indent=4))
    print("*********************************************************************************")
    return high_trade_required_list, mid_trade_required_list