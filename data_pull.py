import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
import os
import pytz

end_date = datetime.now(pytz.UTC)
start_date = end_date - timedelta(days=729) #Use 729 days so you don't get an error for 2 years + a few hours
end_str, start_str = end_date.strftime("%Y-%m-%d"), start_date.strftime("%Y-%m-%d")

print(f'Start date: {start_date} End date: {end_date}')

tickers = ['NKE', 'ROKU', 'ACLS', 'XPER', 'MOV', 'EDR.TO', 'ALL', 'CMCSA', 'GLBE']

script_dir = os.path.dirname(os.path.abspath(__file__)) #Get location of script
os.chdir(script_dir) #Set directory
data_dir = "data/price_data"
os.makedirs(data_dir, exist_ok=True)

data_dict = {}

#Update csv files with new price_data
for t in tickers:
    file_path = f'{data_dir}/{t}_60m.csv'
    print(f"\n Processing {t}...")

    if os.path.exists(file_path):
        old_data = pd.read_csv(file_path, parse_dates=['Datetime'])
        last_updated = old_data['Datetime'].max()

        new_start = last_updated + timedelta(hours=1)
        
        if new_start >= end_date - timedelta(hours=1):
            print("Data already up to date")
            data_dict[t] = old_data
            continue

        print(f'Pulling data from {new_start} to {end_date}')
        df_new = yf.download(t, start=new_start.strftime("%Y-%m-%d"), end=end_date.strftime("%Y-%m-%d"), interval='60m')

        if not df_new.empty:
            df_new.reset_index(inplace=True)
            if isinstance(df_new.columns, pd.MultiIndex):
                df_new.columns = ['_'.join(filter(None, col)).strip() for col in df_new.columns.values]
            df_new['Ticker']=t
            df_updated = pd.concat([old_data, df_new]).drop_duplicates(subset='Datetime').sort_values('Datetime')
            df_updated.to_csv(file_path, index=False)
            data_dict[t]=df_updated
        else:
            print("No new data")
            data_dict[t]=old_data

    #First time pulling data for this ticker    
    else:
        print(f"Downloading initial 2 years of data for {t}")
        df = yf.download(t, start=start_str, end=end_str, interval='60m')
        df.reset_index(inplace=True)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = ['_'.join(filter(None, col)).strip() for col in df.columns.values]
        df['Ticker'] = t
        df.to_csv(file_path, index=False)
        data_dict[t]=df

print('All data added successfully')
