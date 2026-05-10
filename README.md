# 🛒 E-Commerce Data Pipeline

An end-to-end data engineering pipeline that processes real e-commerce sales data using **PySpark**, stores it in **MongoDB**, exposes it via **FastAPI**, and visualizes it on a **Streamlit** dashboard.

---

## 🏗️ Architecture

```
Raw CSV Data
    ↓
PySpark ETL (Extract → Transform → Load)
    ↓
MongoDB (orders, category_summary, region_summary, monthly_trend)
    ↓
FastAPI REST API (http://localhost:8000)
    ↓
Streamlit Dashboard (http://localhost:8501)
```

---

## 🚀 Features

- **Data Generation** — 10,000 realistic e-commerce records with nulls & dirty data
- **PySpark ETL** — Data cleaning, null handling, feature engineering, aggregations
- **MongoDB Storage** — 4 collections: orders, category summary, region summary, monthly trend
- **FastAPI REST API** — 7 endpoints with filtering, pagination & Swagger docs
- **Streamlit Dashboard** — KPIs, revenue charts, regional analysis, orders explorer

---

## 🗂️ Project Structure

```
ecommerce_pipeline/
├── data/
│   └── generate_data.py      # Synthetic data generator
├── pipeline/
│   └── etl.py                # PySpark ETL pipeline
├── api/
│   └── api.py                # FastAPI REST API
├── dashboard/
│   └── app.py                # Streamlit dashboard
├── main.py                   # Run full pipeline
├── requirements.txt
├── .env.example
└── README.md
```

---

## ⚙️ Setup

```bash
# 1. Clone the repo
git clone https://github.com/Harshit3626/Ecommerce-Data-Pipeline.git
cd Ecommerce-Data-Pipeline

# 2. Install dependencies
pip install -r requirements.txt

# 3. Install & start MongoDB
# Download: https://www.mongodb.com/try/download/community
# Start: mongod --dbpath /data/db

# 4. Create .env file
cp .env.example .env

# 5. Run full pipeline (generates data + ETL + loads to MongoDB)
python main.py

# 6. Start FastAPI (Terminal 1)
uvicorn api.api:app --reload --port 8000

# 7. Start Streamlit (Terminal 2)
python -m streamlit run dashboard/app.py
```

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Health check |
| GET | `/api/kpis` | Overall KPI summary |
| GET | `/api/categories` | Revenue by category |
| GET | `/api/regions` | Revenue by region |
| GET | `/api/monthly` | Monthly trend |
| GET | `/api/orders` | Orders with filters |
| GET | `/api/top-products` | Top products by revenue |

📖 **Swagger Docs:** http://localhost:8000/docs

---

## 🛠️ Tech Stack

- **PySpark** — Distributed data processing & ETL
- **MongoDB** — NoSQL document storage
- **FastAPI** — High-performance REST API
- **Streamlit** — Interactive analytics dashboard
- **Python / Pandas / NumPy** — Data manipulation

---

## 👤 Author

**Harshit Srivastava** — AI/ML Engineer
🔗 [LinkedIn](https://www.linkedin.com/in/harshit-srivastava1008/) | [GitHub](https://github.com/Harshit3626)
