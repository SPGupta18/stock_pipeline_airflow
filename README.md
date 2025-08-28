# Dockerized Data Pipeline with Airflow & Postgres

This project builds a **data pipeline** using **Apache Airflow**, **PostgreSQL**, and **pgAdmin**, all running inside Docker.  
It fetches stock price data (IBM, by default, using Alpha Vantage demo API) and loads it into a database for easy viewing.  

---

## Features
- **Airflow DAG** to fetch daily stock prices from Alpha Vantage API.  
- **Postgres database** to store stock data.  
- **pgAdmin web UI** to explore the database.  
- **Dockerized setup** → works the same everywhere.  
- **Auto-created Airflow admin user** (no manual setup needed).  

---

## Project Structure
```
stock_pipeline_airflow/
│── dags/                  # Airflow DAG definition
│── scripts/               # Python scripts for data fetch & load
│── docker/airflow/        # Airflow Dockerfile
│── entrypoint.sh          # Startup script for Airflow
│── requirements.txt       # Python dependencies
│── docker-compose.yml     # Docker services (Airflow, Postgres, pgAdmin)
│── .env                   # Environment variables
│── README.md              # Project documentation
```

---

## Prerequisites
- Install **[Docker Desktop](https://www.docker.com/products/docker-desktop/)**  
- Install **[Git](https://git-scm.com/)** (optional, for cloning)  

---

## Setup & Run

### 1.Clone or extract the project
```bash
git clone <repo_url>
cd stock_pipeline_airflow
```
(or extract the ZIP folder provided)

---

### 2️.Configure environment variables
Edit `.env` file (already included). Default values:
```ini
ALPHA_VANTAGE_API_KEY=demo
STOCK_SYMBOL=IBM

POSTGRES_USER=airflow
POSTGRES_PASSWORD=airflow
POSTGRES_DB=airflow
POSTGRES_PORT=5432

AIRFLOW_ADMIN_USER=admin
AIRFLOW_ADMIN_PASSWORD=admin
AIRFLOW_ADMIN_EMAIL=admin@example.com
AIRFLOW_ADMIN_FIRSTNAME=Air
AIRFLOW_ADMIN_LASTNAME=Flow

PGADMIN_DEFAULT_EMAIL=admin@admin.com
PGADMIN_DEFAULT_PASSWORD=admin
```

> Tip: Replace `demo` with your **real Alpha Vantage API key**.

---

### 3️.Build & start containers
```bash
docker compose up --build -d
```

This starts 3 services:
- **Airflow** → <http://localhost:8080> (login: `admin / admin`)  
- **Postgres** → database running inside container  
- **pgAdmin** → <http://localhost:5050> (login: `admin@admin.com / admin`)  

**If site does't open wait for 2 min.**
**orelse run this:- docker logs sp_airflow --tail=50**


---

### 4️.Access Airflow
1. Open [http://localhost:8080](http://localhost:8080)  
2. Log in with `admin / admin`  
3. Enable the DAG: `stock_pipeline_dag`  
4. Trigger it manually (▶ button)  

This will fetch stock data and insert it into Postgres.

---

### 5️.Access pgAdmin (Database UI)
1. Open [http://localhost:5050](http://localhost:5050)  
2. Log in with:  
   - **Email:** `admin@admin.com`  
   - **Password:** `admin`  

3. **Add a New Server**  
   - Click **“Add New Server”** (in the center of the pgAdmin screen or right-click *Servers → Register → Server*).  

4. **Fill in the connections details**  

   **General Tab**  
   - Name: `StockDB` (or any name you like)  

   **Connection Tab**  
   - Host name/address: `sp_postgres`  
   - Port: `5432`  
   - Database: `airflow`  
   - Username: `airflow`  
   - Password: `airflow`  

   Then click **Save**   

5. **Explore the database**  
   - Expand: `Servers → StockDB → Databases → airflow → Schemas → public → Tables`  
   - You should see a table called **`stock_prices`**.  

6. **View the data**  
   - Right-click on `stock_prices` → **View/Edit Data → All Rows**  
   - You’ll now see the stock data (IBM by default, fetched via the demo API).  

---

## Verify Data with SQL
In pgAdmin, open **Query Tool** and run:
```sql
SELECT * FROM stock_prices ORDER BY date DESC LIMIT 10;
```

You’ll see the most recent stock data.

---

## Stopping & Cleaning Up
Stop all containers:
```bash
docker compose down
```

Stop & remove containers + database data:
```bash
docker compose down -v
```

---

## Expected Output
- Airflow DAG runs successfully  
- Stock prices for IBM inserted into Postgres  
- `stock_prices` table visible in pgAdmin with data like:  

| date       | open   | high   | low    | close  | volume   |
|------------|--------|--------|--------|--------|----------|
| 2025-08-27 | 182.50 | 185.00 | 181.75 | 184.20 | 1,234,567 |
| 2025-08-26 | 180.00 | 183.00 | 179.50 | 182.75 | 987,654   |

---

## Author:- Suraj Prakash Gupta
Project built as a **beginner-friendly Dockerized Data Pipeline** assignment using **Airflow + Postgres + pgAdmin**.
