"""
E-Commerce Data Pipeline — Main Runner
=======================================
Step 1: Generate synthetic data
Step 2: Run PySpark ETL pipeline
Step 3: Start FastAPI server
Step 4: Launch Streamlit dashboard
"""

import os, sys, subprocess

def main():
    print("=" * 60)
    print("  E-Commerce Data Pipeline")
    print("  PySpark + MongoDB + FastAPI + Streamlit")
    print("=" * 60)

    # Step 1: Generate data
    print("\n📊 STEP 1: Generating synthetic e-commerce data...")
    from data.generate_data import generate_ecommerce_data
    generate_ecommerce_data()

    # Step 2: ETL Pipeline
    print("\n⚙️  STEP 2: Running PySpark ETL Pipeline...")
    print("   (Make sure MongoDB is running on localhost:27017)")
    try:
        from pipeline.etl import run_pipeline
        run_pipeline()
    except Exception as e:
        print(f"   ❌ ETL Error: {e}")
        print("   Make sure PySpark and MongoDB are properly installed.")
        return

    print("\n" + "=" * 60)
    print("✅ Pipeline complete! Now start the API and Dashboard:")
    print()
    print("  Terminal 1 — FastAPI:")
    print("  uvicorn api.api:app --reload --port 8000")
    print()
    print("  Terminal 2 — Streamlit:")
    print("  python -m streamlit run dashboard/app.py")
    print()
    print("  API Docs: http://localhost:8000/docs")
    print("  Dashboard: http://localhost:8501")
    print("=" * 60)


if __name__ == "__main__":
    main()
