import pandas as pd
from datetime import datetime, timezone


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