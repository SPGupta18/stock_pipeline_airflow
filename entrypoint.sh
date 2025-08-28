#!/bin/bash
set -e

# Initialize the database
airflow db migrate

# Create the admin user (idempotent: won't fail if already exists)
airflow users create \
  --username ${AIRFLOW_ADMIN_USER:-admin} \
  --password ${AIRFLOW_ADMIN_PASSWORD:-admin} \
  --firstname ${AIRFLOW_ADMIN_FIRSTNAME:-Air} \
  --lastname ${AIRFLOW_ADMIN_LASTNAME:-Flow} \
  --role Admin \
  --email ${AIRFLOW_ADMIN_EMAIL:-admin@example.com} || true

# Start webserver + scheduler
airflow webserver -p 8080 & 
airflow scheduler
