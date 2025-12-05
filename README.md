# Stock Market Data Pipeline with Dagster

> **Assignment Submission for 8byte Internship Program**

A Dockerized data pipeline that automatically fetches, processes, and stores stock market data using Dagster orchestration and PostgreSQL database.

## Features

- **Automated Data Collection**: Fetches stock market data from Alpha Vantage API on a scheduled basis
- **Data Processing**: Parses JSON responses and extracts relevant stock information
- **Database Storage**: Stores data in PostgreSQL with duplicate handling
- **Error Handling**: Comprehensive error management for API failures and missing data
- **Dockerized**: Fully containerized application with Docker Compose
- **Scheduled Execution**: Runs hourly using Dagster's scheduling system

## Architecture

- **Orchestrator**: Dagster (for workflow orchestration and scheduling)
- **Database**: PostgreSQL 15
- **API**: Alpha Vantage (free stock market data API)
- **Language**: Python 3.10

## Prerequisites

- Docker and Docker Compose installed ([Installation Guide](https://docs.docker.com/get-docker/))
- Alpha Vantage API key (free from https://www.alphavantage.co/support/#api-key)
- Git (for cloning the repository)

## Project Structure
```
my_dagster_project/
├── my_dagster_project/          # Main application code
│   ├── stock_fetcher.py         # Data fetching and processing logic
│   ├── definitions.py           # Dagster job and schedule definitions
│   ├── assets.py                # Dagster assets (default)
│   └── __init__.py
├── my_dagster_project_tests/    # Test files
├── docker-compose.yml           # Docker Compose configuration
├── Dockerfile                   # Docker image definition
├── .env                         # Environment variables (not committed)
├── pyproject.toml               # Project metadata
├── setup.py                     # Package setup
└── README.md                    # This file
```

## Setup Instructions

### 1. Clone or Download the Project

Navigate to the project directory:
```bash
cd my_dagster_project
```

### 2. Configure Environment Variables

Create a `.env` file in the project root (already created) and ensure it contains:
```env
# Stock API Configuration
STOCK_API_KEY=your_alpha_vantage_api_key
STOCK_SYMBOL=IBM

# PostgreSQL Configuration
POSTGRES_HOST=postgres
POSTGRES_PORT=5432
POSTGRES_DB=stock_data
POSTGRES_USER=dagster
POSTGRES_PASSWORD=dagster_password
```



### 3. Build and Run the Pipeline

Build and start all services with a single command:
```bash
docker-compose up --build
```

This will:
- Build the Dagster Docker image
- Start PostgreSQL database
- Start Dagster web interface
- Create necessary database tables

### 4. Access Dagster UI

Once the services are running, open your browser and navigate to:
```
http://localhost:3000
```

You should see the Dagster web interface with your `stock_data_pipeline` job.

## Using the Pipeline

### Manual Execution

1. Go to http://localhost:3000
2. Click on "Jobs" in the left sidebar
3. Select `stock_data_pipeline`
4. Click "Launchpad" and then "Launch Run"

### Scheduled Execution

The pipeline is configured to run automatically every hour. You can view scheduled runs in the Dagster UI under "Schedules".

To enable the schedule:
1. Go to "Schedules" in the Dagster UI
2. Find `stock_data_schedule`
3. Toggle it to "Running"

## Database Access

To connect to the PostgreSQL database:
```bash
docker exec -it stock_postgres psql -U dagster -d stock_data
```

View stored stock data:
```sql
SELECT * FROM stock_prices ORDER BY timestamp DESC LIMIT 10;
```

## Stopping the Pipeline

To stop all services:
```bash
docker-compose down
```

To stop and remove all data (including database):
```bash
docker-compose down -v
```

## Error Handling

The pipeline includes robust error handling for:

- **API Failures**: Network timeouts, rate limits, invalid responses
- **Missing Data**: Handles missing fields gracefully with default values
- **Database Errors**: Connection failures, constraint violations
- **Duplicate Data**: Uses UPSERT logic to update existing records

All errors are logged in the Dagster UI for easy debugging.

## Scalability Considerations

- **Configurable Schedule**: Easily adjust the cron schedule in `definitions.py`
- **Multiple Symbols**: Modify to fetch data for multiple stock symbols
- **Database Indexing**: Unique constraint on (symbol, timestamp) prevents duplicates
- **Containerized**: Easy to scale horizontally using Docker orchestration tools

## Troubleshooting

### Services won't start
- Ensure Docker is running
- Check if ports 3000 and 5432 are available
- Verify `.env` file exists and contains valid values

### API errors
- Verify your Alpha Vantage API key is correct
- Check if you've exceeded the API rate limit (5 requests/minute for free tier)
- Ensure you have internet connectivity

### Database connection errors
- Wait for PostgreSQL to fully start (health check in docker-compose)
- Verify database credentials in `.env` file

## Development

To make changes to the pipeline:

1. Modify files in `my_dagster_project/`
2. Restart services: `docker-compose restart dagster`
3. Changes will be reflected in the Dagster UI

## Screenshots

See the `screenshots/` folder for:
- Dagster UI with successful pipeline runs
- Database records showing stored stock data
- Schedule configuration
- Docker containers running

## License

This project is for educational and demonstration purposes.
