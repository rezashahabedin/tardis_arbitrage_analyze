import warnings
warnings.filterwarnings("ignore")
import pandas as pd
from pathlib import Path

def run(df):
    # Ensure required columns exist
    if not all(col in df.columns for col in ['exchange', 'shared_name']):
        print("Error: CSV must contain 'exchange' and 'shared_name' columns.")
        exit(1)

    # Group by shared_name and aggregate exchanges into a comma-separated list
    coin_exchanges = (
        df.groupby('shared_name')
        .agg({
            'exchange': lambda x: ','.join(sorted(set(x))),
            'ticker': lambda x: ','.join(sorted(set(x)))
        })
        .reset_index()
    )

    coin_exchanges.columns = ['shared_name', 'exchanges', 'ticker']

    # Add a column for the number of exchanges per coin
    coin_exchanges['num_exchanges'] = coin_exchanges['exchanges'].apply(lambda x: len(x.split(',')))

    # Sort by number of exchanges (descending) and shared_name (ascending)
    coin_exchanges = coin_exchanges.sort_values(by=['num_exchanges', 'shared_name'], ascending=[False, True])

    # Save to new CSV
    output_csv = Path('data/analyze/coin_exchanges_oct1_2025.csv')
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    coin_exchanges.to_csv(output_csv, index=False)
    print(f"Saved {len(coin_exchanges)} records to {output_csv}")

    print("*********************************************************************************")
    return coin_exchanges