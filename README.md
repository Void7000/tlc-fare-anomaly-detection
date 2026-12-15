# Fare Anomaly and Fraud Detection at Scale

Detecting fare manipulation in New York City yellow-taxi trips with a four-layer
big-data pipeline. The pipeline ingests a month of trip records, validates them
against eight integrity rules, scores them with two unsupervised models, stores
the result as a medallion lakehouse on object storage, and serves the findings
through an indexed relational tier.

## Problem

Taxi fare fraud is a detection problem without labels. No column marks a trip as
fraudulent, so supervised classification is unavailable. The pipeline therefore
treats fraud as a deviation from the behaviour of comparable trips, and it
establishes what "comparable" means per pickup zone before flagging anything.

## The five Vs

| V | How it appears here |
|---|---|
| **Volume** | 2.96 M trip records per month; the design scales by adding months |
| **Veracity** | 8 validation rules gate the Bronze to Silver transition |
| **Value** | Zone-level risk ranking that names where to audit first |
| **Velocity** | Spark Structured Streaming consumes the same data as a live feed |
| **Variety** | Planned: joining weather observations to the trip record |

## Architecture

```
NYC TLC Parquet
      |
      v
[1] Ingestion      file-backed log with Kafka semantics
      |            murmur2 partitioning, offsets, replay, dead-letter topic
      v
[2] Processing     Spark: 8 validation rules, 5 engineered features,
      |            Isolation Forest + K-Means, cross-model agreement
      v
[3] Storage        Delta Lake medallion (Bronze/Silver/Gold) on Cloudflare R2
      |            ACID, time travel, MERGE idempotency, OPTIMIZE/Z-ORDER
      v
[4] Presentation   PostgreSQL serving tier, Plotly dashboard, Folium
                   choropleth, SHAP per-trip explanations
```

## Detection method

Two models score the data independently, which lets their agreement act as a
confidence signal:

- **Isolation Forest** (scikit-learn) on five engineered features
- **K-Means** (Spark MLlib) on the full dataset, flagging small distant clusters

A trip flagged by both is **HIGH** confidence; a trip flagged by one is **LOW**.
Flagged trips are then classified into fare manipulation, speed anomaly, tip
anomaly, meter anomaly, or unclassified.

## Results

See [`results/RESULTS.md`](results/RESULTS.md) for the figures from the latest
run, and [`manifests/`](manifests/) for the per-layer execution records.

## Running it

The notebook runs end to end in Google Colab and needs no local installation.

1. Open `notebooks/TLC_Fraud_Cloud_Pipeline.ipynb` in Colab.
2. Add five secrets under the key icon in the Colab sidebar:
   `R2_ACCOUNT_ID`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `R2_BUCKET`,
   `PG_DSN`.
3. Run all cells. The preflight cell verifies both cloud services before any
   processing begins.

Because state lives in Cloudflare R2 and Aiven PostgreSQL rather than on the
machine, the project runs from any device that has this repository and the
secrets. No credential is stored in this repository.

## Stack

Apache Spark 3.5 with Delta Lake 3.2, scikit-learn, SHAP, Cloudflare R2
(S3-compatible object storage), Aiven for PostgreSQL, Plotly, Dash, Folium,
GeoPandas.

## Data

[NYC TLC Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page),
Yellow Taxi, January 2024. The notebook downloads it automatically; no data file
is committed here.
