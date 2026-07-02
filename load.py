from sqlalchemy import create_engine, text
import os
from dotenv import load_dotenv
import pandas as pd

load_dotenv()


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