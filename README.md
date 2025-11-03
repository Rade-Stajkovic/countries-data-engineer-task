# Countries Data Engineering Task

This project implements a simple **data engineering pipeline** and **interactive dashboard** using the [REST Countries API](https://restcountries.com/).  
It demonstrates a full ETL (Extract, Transform, Load) workflow and data visualization with **PostgreSQL**, **Pandas**, and **Dash**.

---

## Features

- Fetches country data from REST API and stores it in PostgreSQL  
- Cleans, validates, and normalizes JSON data (languages, currencies)  
- Dashboard with:
  - Sortable/searchable country table  
  - Dynamic flag display for selected country  
- Includes pgAdmin for database inspection  
- Fully containerized with Docker Compose  

---

## Quick Start

### Clone and configure
```bash
git clone https://github.com/Rade-Stajkovic/countries-data-engineer-task.git
cd countries-data-engineer-task
cp .env.example .env
```

Update `.env` if needed (default credentials work for local use).

---

### Run all services
```bash
docker compose up -d --build
```

Services started:
- **PostgreSQL** — stores country data  
- **ETL** — extracts and loads data  
- **Dashboard** — interactive Dash app  
- **pgAdmin** — database management UI  

---

### Open in browser

| Service | URL | Credentials |
|----------|-----|-------------|
| Dashboard | [http://localhost:8050](http://localhost:8050) | — |
| pgAdmin | [http://localhost:5050](http://localhost:5050) | Email: `admin@admin.com`,  Password: `admin` |

**pgAdmin connection settings:**
- Host: `postgres`  
- Port: `5432`  
- User: `admin`  
- Password: `admin`  
- DB: `stgedw`

---

## Tech Stack

- **Python 3.11**, **Pandas**, **SQLAlchemy**
- **PostgreSQL 14**
- **Dash (Plotly)**
- **Docker Compose**

---

## Clean up
```bash
docker compose down -v
```

---

## Author
**Radomir Stajkovic**  
📧 radestajkovic25@gmail.com  
💼 [LinkedIn](www.linkedin.com/in/rade-stajkovic)
