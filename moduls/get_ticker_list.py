import warnings
warnings.filterwarnings("ignore")
import requests
import pandas as pd
from datetime import datetime

def run():
    # Target date
    target_date = "2025-10-01"
    target_date_dt = datetime.strptime(target_date, "%Y-%m-%d")

    # Get all supported exchanges
    url = "https://api.tardis.dev/v1/exchanges"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        exchanges = response.json()
    except Exception as e:
        print(f"Error fetching exchanges: {e}")
        exchanges = []

    # Collect ticker data
    data = []
    for exchange in exchanges:
        exchange_id = exchange['id']
        if not exchange['enabled'] or not exchange['supportsDatasets']:
            print(f"Skipping {exchange_id} (disabled or no datasets)")
            continue
        try:
            # Fetch exchange details
            url = f"https://api.tardis.dev/v1/exchanges/{exchange_id}"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            exchange_data = response.json()
            
            # Filter symbols for the target date
            symbols = exchange_data.get('availableSymbols', [])
            for symbol in symbols:
                since = datetime.strptime(symbol['availableSince'], "%Y-%m-%dT%H:%M:%S.%fZ")
                to = symbol.get('availableTo')
                to_dt = datetime.strptime(to, "%Y-%m-%dT%H:%M:%S.%fZ") if to else None
                # Check if symbol was active on target date
                if since <= target_date_dt and (to_dt is None or to_dt >= target_date_dt):
                    data.append({
                        'exchange': exchange_id,
                        'ticker': symbol['id'],
                        'date': target_date
                    })
            print(f"getting {exchange_id} data")
        except Exception as e:
            print(f"Error for {exchange_id}: {e}")
        # Polite delay to avoid rate limits
        import time
        time.sleep(0.1)

    # Save to CSV
    if data:
        df = pd.DataFrame(data)
        return True, df
    return False, None