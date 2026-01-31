# Setup Guide

Quick setup for running BigQuery queries locally.

## Prerequisites

- Google account
- Python 3.8+

## Setup (5 minutes)

### 1. Install Google Cloud SDK

```bash
# macOS
brew install --cask google-cloud-sdk

# Other: https://cloud.google.com/sdk/docs/install
```

### 2. Authenticate

```bash
# Login to Google Cloud
gcloud auth login

# Setup application credentials for Python
gcloud auth application-default login
```

### 3. Configure Project

```bash
# List projects (or create one at console.cloud.google.com)
gcloud projects list

# Set active project
gcloud config set project PROJECT_ID

# Set quota project
gcloud auth application-default set-quota-project PROJECT_ID

# Enable BigQuery API
gcloud services enable bigquery.googleapis.com
```

### 4. Install Python Dependencies

```bash
pip install -r requirements.txt
```

## Verify Setup

```bash
# Test BigQuery access
bq query --use_legacy_sql=false 'SELECT 1 AS test'

# Run a query
cd part1_sql_analysis/question1_aggregation
python run.py
```

## Alternative: No Setup Required

Use [BigQuery Console](https://console.cloud.google.com/bigquery) instead:
1. Open console, create/select project
2. Copy any `query.sql` file
3. Paste and run

