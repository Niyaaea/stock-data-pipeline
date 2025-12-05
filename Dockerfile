FROM python:3.10-slim

# Set working directory
WORKDIR /opt/dagster/app

# Install system dependencies required by psycopg2 + Dagster
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy project files first (for dependency caching)
COPY pyproject.toml poetry.lock* requirements.txt* ./

# Upgrade pip and install python dependencies
RUN pip install --no-cache-dir --upgrade pip

# If your project uses requirements.txt
RUN if [ -f "requirements.txt" ]; then pip install --no-cache-dir -r requirements.txt; fi

# If your project uses pyproject / poetry
RUN if [ -f "pyproject.toml" ]; then pip install --no-cache-dir .; fi

# Install Dagster + Dagit explicitly
RUN pip install --no-cache-dir dagster dagit python-dotenv requests psycopg2-binary

# Copy entire project
COPY . .

# Expose Dagit default port
EXPOSE 3000

# Set environment variable for Dagster home
ENV DAGSTER_HOME=/opt/dagster/app

# Default command: run Dagit UI
CMD ["dagit", "-h", "0.0.0.0", "-p", "3000"]
