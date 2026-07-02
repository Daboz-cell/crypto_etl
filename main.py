from extract import extract_market_data
from transform import transform_market_data
from load import load_market_data

# Main function controlling the ETL pipeline
def main():
    data=extract_market_data()
    df=transform_market_data(data)
    load_market_data(df)

    print('ETL process completed successfully.')


if __name__=="__main__":
    main()
