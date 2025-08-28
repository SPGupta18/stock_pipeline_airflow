from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys

# -----------------------------
# Import custom script
# -----------------------------
sys.path.append('/opt/airflow/scripts')   # Make scripts importable
from fetch_stock import fetch_and_store


# -----------------------------
# Default DAG arguments
# -----------------------------
default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}


# -----------------------------
# DAG definition
# -----------------------------
with DAG(
    dag_id='stock_pipeline_dag',
    description='Fetch stock data from Alpha Vantage API and load into Postgres',
    default_args=default_args,
    schedule_interval='@daily',
    start_date=datetime(2025, 1, 1),
    catchup=False,
    tags=['stocks', 'alpha_vantage', 'postgres'],
) as dag:

    # Task: Fetch & store stock data
    fetch_and_store_task = PythonOperator(
        task_id='fetch_and_store_task',
        python_callable=fetch_and_store,
    )

    # Task dependencies (only one task here)
    fetch_and_store_task
