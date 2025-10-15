import warnings
warnings.filterwarnings("ignore")
import pandas as pd
import re
from pathlib import Path

def run(df):
    # Filter out exchanges with "future" or "perpetual" in their names (case-insensitive)
    df = df[~df['exchange'].str.contains(r'futures|delivery|options|swap|derivatives|us', case=False, na=False)]
    print(f"Filtered out exchanges with 'future' or 'perpetual'. Remaining exchanges: {df['exchange'].nunique()}")

    # Function to clean ticker and create shared name
    def clean_ticker(ticker):
        ticker = ticker.lower()
        
        if re.search(r'\d{3,}', ticker) or re.match(r'.+-\d{8}-.*', ticker):
            return None 
        cleaned = re.sub(r'[/_\-]', '', ticker)
        
        if not cleaned.isalnum():
            return None
        
        return cleaned

    # Apply cleaning to create shared_name column
    df['shared_name'] = df['ticker'].apply(clean_ticker)

    df = df.dropna(subset=['shared_name'])

    # Reorder columns
    df = df[['exchange', 'ticker', 'shared_name', 'date']]

    # Print summary
    summary = df.groupby('exchange').agg({'ticker': 'count', 'shared_name': 'nunique'})
    summary.columns = ['num_tickers', 'num_unique_shared_names']
    print("\nSummary by Exchange:")
    print(summary.sort_values('num_tickers', ascending=False).to_string())

    output_csv = Path("data/analyze/tickers_oct1_2025_cleaned.csv")

    # Ensure the parent directory exists
    output_csv.parent.mkdir(parents=True, exist_ok=True)

    df.to_csv(output_csv, index=False)
    print(f"Saved {len(df)} records to {output_csv}")
    print("*********************************************************************************")
    return df