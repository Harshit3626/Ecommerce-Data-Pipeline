"""
FastAPI REST API
================
Exposes MongoDB data via clean REST endpoints.
"""

from fastapi import FastAPI, HTTPException, Query
from pymongo import MongoClient
from typing import Optional
import os
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME   = "ecommerce_db"

app = FastAPI(
    title="E-Commerce Analytics API",
    description="REST API for E-Commerce Sales Pipeline — built with FastAPI + MongoDB + PySpark",
    version="1.0.0"
)

# ── MongoDB client ─────────────────────────────────────────────────────────
def get_db():
    client = MongoClient(MONGO_URI)
    return client[DB_NAME]


# ── Health check ───────────────────────────────────────────────────────────
@app.get("/", tags=["Health"])
def root():
    return {
        "status": "running",
        "app": "E-Commerce Analytics API",
        "version": "1.0.0"
    }


@app.get("/health", tags=["Health"])
def health():
    try:
        db = get_db()
        db.command("ping")
        return {"status": "healthy", "mongodb": "connected"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"MongoDB error: {str(e)}")


# ── KPI Summary ────────────────────────────────────────────────────────────
@app.get("/api/kpis", tags=["Analytics"])
def get_kpis():
    """Get overall KPI summary."""
    db = get_db()
    orders = list(db["orders"].find({}, {"_id": 0}))
    if not orders:
        raise HTTPException(status_code=404, detail="No data found. Run the ETL pipeline first.")

    total_revenue = sum(o.get("revenue", 0) for o in orders)
    total_orders  = len(orders)
    avg_order_val = round(total_revenue / total_orders, 2) if total_orders else 0
    avg_rating    = round(sum(o.get("rating", 0) for o in orders) / total_orders, 2)

    return {
        "total_orders":    total_orders,
        "total_revenue":   round(total_revenue, 2),
        "avg_order_value": avg_order_val,
        "avg_rating":      avg_rating,
    }


# ── Category summary ───────────────────────────────────────────────────────
@app.get("/api/categories", tags=["Analytics"])
def get_categories():
    """Get sales summary by product category."""
    db = get_db()
    data = list(db["category_summary"].find({}, {"_id": 0}))
    if not data:
        raise HTTPException(status_code=404, detail="No data. Run ETL pipeline first.")
    return {"categories": data}


# ── Region summary ─────────────────────────────────────────────────────────
@app.get("/api/regions", tags=["Analytics"])
def get_regions():
    """Get sales summary by region."""
    db = get_db()
    data = list(db["region_summary"].find({}, {"_id": 0}))
    if not data:
        raise HTTPException(status_code=404, detail="No data. Run ETL pipeline first.")
    return {"regions": data}


# ── Monthly trend ──────────────────────────────────────────────────────────
@app.get("/api/monthly", tags=["Analytics"])
def get_monthly(year: Optional[int] = Query(None, description="Filter by year e.g. 2024")):
    """Get monthly revenue trend."""
    db   = get_db()
    filt = {"order_year": year} if year else {}
    data = list(db["monthly_trend"].find(filt, {"_id": 0})
                .sort([("order_year", 1), ("order_month", 1)]))
    if not data:
        raise HTTPException(status_code=404, detail="No data. Run ETL pipeline first.")
    return {"monthly_trend": data}


# ── Orders ─────────────────────────────────────────────────────────────────
@app.get("/api/orders", tags=["Orders"])
def get_orders(
    limit:    int = Query(50,   description="Number of records to return"),
    category: Optional[str] = Query(None, description="Filter by category"),
    region:   Optional[str] = Query(None, description="Filter by region"),
    status:   Optional[str] = Query(None, description="Filter by order status"),
):
    """Get orders with optional filters."""
    db   = get_db()
    filt = {}
    if category: filt["category"]     = category
    if region:   filt["region"]       = region
    if status:   filt["order_status"] = status

    data = list(db["orders"].find(filt, {"_id": 0}).limit(limit))
    return {"count": len(data), "orders": data}


# ── Top products ───────────────────────────────────────────────────────────
@app.get("/api/top-products", tags=["Analytics"])
def get_top_products(limit: int = Query(10, description="Top N products")):
    """Get top products by revenue."""
    db = get_db()
    pipeline = [
        {"$group": {
            "_id": "$product_name",
            "total_revenue": {"$sum": "$revenue"},
            "total_orders":  {"$sum": 1},
            "avg_rating":    {"$avg": "$rating"},
        }},
        {"$sort": {"total_revenue": -1}},
        {"$limit": limit},
        {"$project": {
            "_id": 0,
            "product_name":  "$_id",
            "total_revenue": {"$round": ["$total_revenue", 2]},
            "total_orders":  1,
            "avg_rating":    {"$round": ["$avg_rating", 1]},
        }}
    ]
    data = list(db["orders"].aggregate(pipeline))
    return {"top_products": data}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)
