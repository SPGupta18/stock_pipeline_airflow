FROM apache/airflow:2.9.2

# Copy requirements file
COPY requirements.txt /requirements.txt

# Switch to airflow user before installing packages
USER airflow

RUN pip install --no-cache-dir -r /requirements.txt
