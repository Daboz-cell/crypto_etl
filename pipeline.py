import pandas as pd
from datetime import datetime, timezone
from sqlalchemy import create_engine, text
import os
from dotenv import load_dotenv
import requests

load_dotenv()

def extract_market_data():
    selected_coins = [
    "btc-bitcoin",
    "eth-ethereum",
    "usdt-tether",
    "bnb-binance-coin",
    "usdc-usd-coin",
    ]
    data = []
    for coin in selected_coins:
        url = f"https://api.coinpaprika.com/v1/tickers/{coin}"
        response = requests.get(url)

        print(coin, response.status_code)
        if response.status_code == 200:
            data.append(response.json())
        else:
            print(response.text)

    return data

def categorize_change(pct):
    if pct >= 5:
        return "strong_gain"
    elif pct > 0:
        return "mild_gain"
    elif pct == 0:
        return "flat"
    elif pct > -5:
        return "mild_loss"
    else:
        return "strong_loss"


def transform_market_data(data):
    df = pd.DataFrame(data)

    # Flatten the nested quotes column
    quotes_df = pd.json_normalize(df["quotes"])
    #drop the quotes column then concat the original df with the quotes df(unpacked version of quotes)
    df = pd.concat([df.drop(columns=["quotes"]), quotes_df], axis=1)

    # Keep only the columns we need
    useful_cols = ["id", "name", "symbol", "rank", "USD.price",
                   "USD.volume_24h", "USD.market_cap", "USD.percent_change_24h"]
    df = df[useful_cols]

    # Rename to clean names
    df = df.rename(columns={
        "name": "coin_name",
        "rank": "market_rank",
        "USD.price": "price_usd",
        "USD.volume_24h": "daily_volume_usd",
        "USD.market_cap": "market_cap_usd",
        "USD.percent_change_24h": "daily_percent_change",
    })

    # Record the exact time this data was pulled
    df["extraction_timestamp"] = datetime.now(timezone.utc)
    # Derived column(market_cap_to_volume_ratio): how much of the coin's market cap trades daily (liquidity signal)
    df["market_cap_to_volume_ratio"] = (df["market_cap_usd"] / df["daily_volume_usd"]).round(4)
    #To run  categorize_change function on each row's percent change
    df["price_change_category"] = df["daily_percent_change"].apply(categorize_change)

    return df

def load_market_data(df):
    DATABASE_NAME = os.getenv('DATABASE_NAME')
    DATABASE_USER = os.getenv('DATABASE_USER')
    DATABASE_PORT = os.getenv('DATABASE_PORT')
    DATABASE_PASSWORD = os.getenv('DATABASE_PASSWORD')
    DATABASE_HOST = os.getenv('DATABASE_HOST')

    engine = create_engine(f'postgresql+psycopg2://{DATABASE_USER}:{DATABASE_PASSWORD}@{DATABASE_HOST}:{DATABASE_PORT}/{DATABASE_NAME}')

    # Quick test that the connection actually works before loading data
    with engine.connect() as conn:
        result = conn.execute(text('select 1;'))
        for i in result:
            print(i)

    df.to_sql('crypto_market_data', engine, if_exists='append', index=False)
    print("Data loaded into crypto_market_data table")

    return engine


def read_market_data(engine):
    return pd.read_sql("SELECT * FROM crypto_market_data", con=engine) 