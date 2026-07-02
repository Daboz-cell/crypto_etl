import requests


selected_coins = [
    "btc-bitcoin",
    "eth-ethereum",
    "usdt-tether",
    "bnb-binance-coin",
    "usdc-usd-coin",
]


def extract_market_data():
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


