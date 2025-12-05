import os
from dagster import Definitions, ScheduleDefinition, job, op, OpExecutionContext
from .stock_fetcher import StockDataFetcher

@op
def fetch_and_store_stock_data(context: OpExecutionContext):
    """Dagster operation to fetch and store stock data"""
    fetcher = StockDataFetcher()
    result = fetcher.run()
    
    if result["status"] == "success":
        context.log.info(f"Successfully processed {result['records_processed']} records")
    else:
        context.log.error(f"Failed to process stock data: {result['error']}")
        raise Exception(result['error'])
    
    return result

@job
def stock_data_pipeline():
    """Dagster job for stock data pipeline"""
    fetch_and_store_stock_data()

# Schedule to run every hour
stock_data_schedule = ScheduleDefinition(
    job=stock_data_pipeline,
    cron_schedule="0 * * * *",  # Every hour at minute 0
)

defs = Definitions(
    jobs=[stock_data_pipeline],
    schedules=[stock_data_schedule],
)