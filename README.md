# Crypto ETL Pipeline

A simple ETL (Extract, Transform, Load) pipeline that pulls live market data
for 5 cryptocurrencies from the CoinPaprika API, cleans and enriches it using
pandas, and loads it into a PostgreSQL database running in Docker.

Built as a portfolio project to practice data engineering fundamentals:
working with APIs, transforming data with pandas, loading into a relational
database, and containerizing everything with Docker.

---

## What it does

**Extract** — calls the CoinPaprika public API (no account or API key needed)
for 5 coins: Bitcoin, Ethereum, Tether, BNB, and USDC. Each coin returns a
nested JSON object with price, volume, market cap, and percent change data.

**Transform** — cleans and reshapes that raw JSON into a flat, analysis-ready
table:
1. Flattens the nested `quotes` column (which is a dictionary inside a
   dictionary) into regular flat columns using `pd.json_normalize`.
2. Selects only the useful fields, dropping noise we don't need.
3. Renames columns to clear, consistent snake_case names
   (e.g. `USD.price` → `price_usd`).
4. Adds an `extraction_timestamp` column recording the exact UTC time this
   pipeline ran — so when you run it multiple times, each snapshot is
   identifiable and you can track price changes over time.
5. Creates two derived columns:
   - `market_cap_to_volume_ratio` — divides market cap by 24h volume.
     This is a liquidity signal: a low ratio means the coin trades actively
     relative to its total size (easy to buy/sell); a high ratio means most
     of the coin just sits in wallets and barely trades (harder to move large
     amounts without affecting the price).
   - `price_change_category` — converts the raw 24h percent change number
     into a plain-English label: `strong_gain`, `mild_gain`, `flat`,
     `mild_loss`, or `strong_loss`. This makes it easier to scan across coins
     at a glance rather than interpreting raw percentages every time.

**Load** — saves the cleaned DataFrame into a PostgreSQL table called
`crypto_market_data`, appending each run as a new snapshot rather than
overwriting. This means every time you run the pipeline you build up a
history of price snapshots you can query and compare over time.

---

## Project structure
crypto_etl/
├── extract.py          # hits the CoinPaprika API, returns raw JSON
├── transform.py        # cleans, flattens, renames, adds derived columns
├── load.py             # connects to Postgres and loads the data
├── main.py             # wires extract -> transform -> load together
├── Dockerfile          # recipe for building the Python app container
├── docker-compose.yml  # runs Postgres + ETL app together with one command
├── requirements.txt    # Python dependencies
├── .env                # credentials — create this yourself, don't commit it
└── README.md
