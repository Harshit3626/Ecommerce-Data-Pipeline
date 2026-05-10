"""
ETL Pipeline — PySpark
======================
Extract  : Read raw CSV
Transform : Clean, enrich, aggregate
Load      : Write to MongoDB
"""

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import DoubleType, IntegerType
import os
from dotenv import load_dotenv
load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME   = "ecommerce_db"


def create_spark_session():
    """Create Spark session with MongoDB connector."""
    spark = (
        SparkSession.builder
        .appName("EcommerceETLPipeline")
        .config("spark.jars.packages",
                "org.mongodb.spark:mongo-spark-connector_2.12:3.0.1")
        .config("spark.mongodb.write.connection.uri", MONGO_URI)
        .config("spark.mongodb.read.connection.uri",  MONGO_URI)
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("WARN")
    print("✅ Spark session created")
    return spark


# ── EXTRACT ────────────────────────────────────────────────────────────────
def extract(spark, path="data/raw_ecommerce.csv"):
    print("\n📥 EXTRACT: Reading raw CSV...")
    df = spark.read.csv(path, header=True, inferSchema=True)
    print(f"   Rows: {df.count():,} | Columns: {len(df.columns)}")
    return df


# ── TRANSFORM ──────────────────────────────────────────────────────────────
def transform(df):
    print("\n🔄 TRANSFORM: Cleaning and enriching data...")

    # 1. Drop duplicates
    df = df.dropDuplicates(["order_id"])

    # 2. Handle nulls — fill missing unit_price with category median via avg
    avg_price = df.groupBy("category").agg(
        F.avg("unit_price").alias("avg_price")
    )
    df = df.join(avg_price, on="category", how="left")
    df = df.withColumn(
        "unit_price",
        F.when(F.col("unit_price").isNull(), F.col("avg_price"))
         .otherwise(F.col("unit_price"))
    ).drop("avg_price")

    # 3. Recalculate revenue after null fix
    df = df.withColumn(
        "revenue",
        F.round(F.col("unit_price") * F.col("quantity") * (1 - F.col("discount")), 2)
    )

    # 4. Parse date & extract features
    df = df.withColumn("order_date", F.to_date("order_date"))
    df = df.withColumn("order_year",    F.year("order_date"))
    df = df.withColumn("order_month",   F.month("order_date"))
    df = df.withColumn("order_quarter", F.quarter("order_date"))
    df = df.withColumn("order_dayofweek", F.dayofweek("order_date"))

    # 5. Revenue tier
    df = df.withColumn("revenue_tier",
        F.when(F.col("revenue") < 1000,  "Low")
         .when(F.col("revenue") < 10000, "Medium")
         .when(F.col("revenue") < 50000, "High")
         .otherwise("Premium")
    )

    # 6. Filter out cancelled orders for analytics
    df_clean = df.filter(F.col("order_status") != "Cancelled")

    print(f"   ✅ Cleaned rows: {df_clean.count():,}")
    return df_clean


# ── AGGREGATIONS ───────────────────────────────────────────────────────────
def aggregate(df):
    print("\n📊 AGGREGATING: Computing KPIs...")

    # Sales by category
    cat_agg = (
        df.groupBy("category")
          .agg(
              F.count("order_id").alias("total_orders"),
              F.round(F.sum("revenue"), 2).alias("total_revenue"),
              F.round(F.avg("revenue"), 2).alias("avg_order_value"),
              F.round(F.avg("rating"), 2).alias("avg_rating"),
              F.round(F.avg("discount") * 100, 1).alias("avg_discount_pct"),
          )
          .orderBy(F.desc("total_revenue"))
    )

    # Sales by region
    region_agg = (
        df.groupBy("region")
          .agg(
              F.count("order_id").alias("total_orders"),
              F.round(F.sum("revenue"), 2).alias("total_revenue"),
          )
          .orderBy(F.desc("total_revenue"))
    )

    # Monthly trend
    monthly = (
        df.groupBy("order_year", "order_month")
          .agg(
              F.count("order_id").alias("orders"),
              F.round(F.sum("revenue"), 2).alias("revenue"),
          )
          .orderBy("order_year", "order_month")
    )

    return cat_agg, region_agg, monthly


# ── LOAD ───────────────────────────────────────────────────────────────────
def load_to_mongo(df, cat_agg, region_agg, monthly):
    print("\n📤 LOAD: Writing to MongoDB...")

    # def write_collection(data, collection):
    #     (data.write
    #          .format("com.mongodb.spark.sql.DefaultSource")
    #          .mode("overwrite")
    #          .option("database",   DB_NAME)
    #          .option("collection", collection)
    #          .save())
        
    def write_collection(data, collection):
        (data.write
            .format("com.mongodb.spark.sql.DefaultSource")
            .mode("overwrite")
            .option("uri", "mongodb://127.0.0.1:27017")
            .option("database", DB_NAME)
            .option("collection", collection)
            .save())
        print(f"   ✅ {collection}: {data.count():,} documents")

    write_collection(df,          "orders")
    write_collection(cat_agg,     "category_summary")
    write_collection(region_agg,  "region_summary")
    write_collection(monthly,     "monthly_trend")


# ── MAIN ───────────────────────────────────────────────────────────────────
def run_pipeline():
    print("=" * 55)
    print("  E-Commerce ETL Pipeline — PySpark + MongoDB")
    print("=" * 55)

    spark = create_spark_session()

    raw_df   = extract(spark)
    clean_df = transform(raw_df)
    cat_agg, region_agg, monthly = aggregate(clean_df)
    load_to_mongo(clean_df, cat_agg, region_agg, monthly)

    print("\n" + "=" * 55)
    print("✅ Pipeline complete!")
    print(f"   DB: {DB_NAME}")
    print(f"   Collections: orders, category_summary, region_summary, monthly_trend")
    print("=" * 55)

    spark.stop()


if __name__ == "__main__":
    run_pipeline()
