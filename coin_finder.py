from moduls import get_ticker_list, clean_names, find_most_comun_coins, distrobution_cal
import warnings
warnings.filterwarnings("ignore")
success, raw_df = get_ticker_list.run()
if success:

    claned_df = clean_names.run(raw_df)
    most_comun_coins = find_most_comun_coins.run(claned_df)
    high_trade_dict,mid_trade_dict = distrobution_cal.run(most_comun_coins)
else:
    print("no data to proceed")