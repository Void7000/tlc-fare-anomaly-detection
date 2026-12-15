# Run Results

Generated: 2026-12-15T08:25:58.389974+00:00

Produced by the cloud pipeline: Cloudflare R2 (lake) + Aiven PostgreSQL (serving).


## Cloud footprint

- Cloudflare R2: **122 objects**, **441.7 MB**
  - `figures/`: 5 objects
  - `lakehouse/`: 101 objects
  - `manifests/`: 3 objects
  - `models/`: 13 objects
- Aiven PostgreSQL: **2,128 rows** across 7 serving tables
  - `zone_risk`: 76
  - `anomaly_summary`: 11
  - `hourly_rates`: 24
  - `borough_rollup`: 6
  - `validation_rules`: 8
  - `top_anomalies`: 2,000
  - `pipeline_runs`: 3

## Headline metrics

| Metric | Value | Unit |
|---|---:|---|
| anomaly_rate_pct | 4.26 | percent |
| high_confidence | 8,615.00 | records |
| high_conf_rate_pct | 1.72 | percent |
| scored_records | 501,254.00 | records |
| silver_records | 2,687,607.00 | records |
| total_anomalies | 21,363.00 | records |
| type_a_count | 5,215.00 | records |
| type_b_count | 845.00 | records |
| type_c_count | 469.00 | records |
| type_d_count | 456.00 | records |
| zones_monitored | 76.00 | zones |

## Riskiest zones (>= 1,000 trips)

| Zone | Borough | Trips | Anomalies | Rate % |
|---|---|---:|---:|---:|
| JFK Airport | Queens | 24,054 | 3,498 | 14.54 |
| East Elmhurst | Queens | 2,110 | 151 | 7.16 |
| Yorkville West | Manhattan | 10,267 | 642 | 6.25 |
| LaGuardia Airport | Queens | 15,771 | 933 | 5.92 |
| Yorkville East | Manhattan | 6,807 | 345 | 5.07 |
| UN/Turtle Bay South | Manhattan | 5,782 | 285 | 4.93 |
| Lenox Hill West | Manhattan | 12,627 | 616 | 4.88 |
| East Harlem South | Manhattan | 2,899 | 137 | 4.73 |
| Upper West Side North | Manhattan | 11,037 | 519 | 4.70 |
| Clinton East | Manhattan | 12,987 | 597 | 4.60 |

Zones below 1,000 trips are excluded: their rates are sampling noise.

## Local artefacts at end of run

- Delta lake on disk: 442.7 MB
- Serving database: 0.53 MB
- Serialised models: 1.95 MB

## Layer manifests


### Layer 1

```json
{
  "layer": "ingestion",
  "generated_at": "2026-12-15T07:05:23.649993+00:00",
  "topic": "trips.raw",
  "topic_dir": "/content/kafka_sim/topics/trips.raw",
  "dlq_topic": "trips.dlq",
  "dlq_dir": "/content/kafka_sim/topics/trips.dlq",
  "num_partitions": 6,
  "end_offsets": {
    "0": 20212,
    "1": 26894,
    "2": 72871,
    "3": 57004,
    "4": 32861,
    "5": 40159
  },
  "total_records": 250001,
  "log_size_bytes": 130756313,
  "segment_count": 320,
  "key_field": "PULocationID",
  "producer_metrics": {
    "records_sent": 250001,
    "bytes_sent": 107611949,
    "batches_flushed": 320,
    "schema_errors": 0,
    "elapsed_sec": 33.52,
    "records_per_sec": 7458.1,
    "mb_per_sec": 3.21,
    "avg_record_bytes": 430.4
  },
  "source_file": "/content/data/yellow_tripdata_2024-01.parquet",
  "zone_lookup_file": "/content/data/taxi_zone_lookup.csv"
}
```

### Layer 2

```json
{
  "layer": "processing",
  "generated_at": "2026-12-15T07:19:28.562469+00:00",
  "spark_version": "3.5.3",
  "batch": {
    "raw_records": 2964624,
    "valid_records": 2690998,
    "rejected_records": 273626,
    "pass_rate_pct": 90.77,
    "featured_records": 2687107,
    "rule_failures": {
      "R1_positive_distance": 60371,
      "R2_nonneg_fare": 37448,
      "R3_total_gte_fare": 35339,
      "R4_min_duration": 27621,
      "R5_max_duration": 1878,
      "R6_valid_passengers": 171627,
      "R7_valid_zones": 31527,
      "R8_no_zero_fare_trip": 474
    }
  },
  "models": {
    "kmeans": {
      "k": 8,
      "threshold": 2.225906561881121,
      "flagged": 80661,
      "path": "/content/models/kmeans_pipeline",
      "train_seconds": 102.02,
      "trained_on_records": 2687107
    },
    "isolation_forest": {
      "n_estimators": 200,
      "contamination": 0.03,
      "sample_size": 500855,
      "flagged": 15026,
      "path": "/content/models/isolation_forest.joblib",
      "train_seconds": 7.91
    }
  },
  "anomalies": {
    "scored_records": 500855,
    "flagged": 21344,
    "high_confidence": 8607,
    "low_confidence": 12737,
    "by_type": {
      "A_fare_manipulation": 3528,
      "B_speed_anomaly": 842,
      "C_tip_anomaly": 469,
      "D_meter_anomaly": 456,
      "E_unclassified": 17023
    },
    "multi_type": 1052
  },
  "streaming": {
    "ran": true,
    "micro_batches": 8,
    "records_processed": 235978,
    "mean_throughput_rec_per_sec": 2698.0
  },
  "performance": {
    "single_pass_validation_sec": 32.97,
    "naive_multipass_sec": 1.82,
    "speedup": 0.06,
    "stage_timings": [
      {
        "stage": "Count raw records",
        "seconds": 2.86
      },
      {
        "stage": "Validate + aggregate (1 pass)",
        "seconds": 1.17
      },
      {
        "stage": "Engineer features + count",
        "seconds": 0.24
      },
      {
        "stage": "Zone baseline aggregation",
        "seconds": 0.27
      },
      {
        "stage": "K-Means transform + count",
        "seconds": 0.23
      },
      {
        "stage": "Classification + count",
        "seconds": 0.34
      },
      {
        "stage": "Zone risk ranking",
        "seconds": 0.28
      }
    ]
  },
  "outputs": [
    {
      "name": "silver_trips",
      "path": "/content/layer2_output/silver_trips",
      "rows": 2687107,
      "bytes": 128778530
    },
    {
      "name": "gold_scored_trips",
      "path": "/content/layer2_output/gold_scored_trips",
      "rows": 500855,
      "bytes": 32338406
    },
    {
      "name": "gold_zone_risk",
      "path": "/content/layer2_output/gold_zone_risk",
      "rows": 76,
      "bytes": 10277
    },
    {
      "name": "gold_zone_baseline",
      "path": "/content/layer2_output/gold_zone_baseline",
      "rows": 165,
      "bytes": 21632
    },
    {
      "name": "ref_validation_rules",
      "path": "/content/layer2_output/ref_validation_rules",
      "rows": 8,
      "bytes": 3183
    },
    {
      "name": "ref_ratecode_summary",
      "path": "/content/layer2_output/ref_ratecode_summary",
      "rows": 7,
      "bytes": 4488
    },
    {
      "name": "gold_hourly_rates",
      "path": "/content/layer2_output/gold_hourly_rates",
      "rows": 24,
      "bytes": 3121
    }
  ],
  "feature_cols": [
    "fare_per_mile",
    "fare_per_minute",
    "tip_percentage",
    "speed_mph",
    "cost_per_minute"
  ],
  "zone_lookup_file": "/content/data/taxi_zone_lookup.csv"
}
```

### Layer 3

```json
{
  "layer": "storage",
  "generated_at": "2026-12-15T07:34:32.237989+00:00",
  "architecture": "medallion (bronze/silver/gold) + relational serving layer",
  "lake_root": "/content/lakehouse",
  "lake_tables": {
    "bronze_trips": {
      "path": "/content/lakehouse/bronze/trips_raw",
      "format": "delta",
      "version": 0,
      "rows": 250001,
      "data_files": 1,
      "data_bytes": 10818827,
      "log_entries": 2
    },
    "silver_trips": {
      "path": "/content/lakehouse/silver/trips_validated",
      "format": "delta",
      "version": 2,
      "rows": 2687607,
      "data_files": 69,
      "data_bytes": 237039347,
      "log_entries": 6
    },
    "gold_scored_trips": {
      "path": "/content/lakehouse/gold/scored_trips",
      "format": "delta",
      "version": 4,
      "rows": 501254,
      "data_files": 5,
      "data_bytes": 191158287,
      "log_entries": 10
    },
    "gold_zone_risk": {
      "path": "/content/lakehouse/gold/zone_risk",
      "format": "delta",
      "version": 3,
      "rows": 76,
      "data_files": 4,
      "data_bytes": 56365,
      "log_entries": 12
    },
    "gold_hourly_rates": {
      "path": "/content/lakehouse/gold/hourly_rates",
      "format": "delta",
      "version": 0,
      "rows": 24,
      "data_files": 1,
      "data_bytes": 2122,
      "log_entries": 2
    },
    "gold_borough_rollup": {
      "path": "/content/lakehouse/gold/borough_rollup",
      "format": "delta",
      "version": 0,
      "rows": 6,
      "data_files": 1,
      "data_bytes": 3908,
      "log_entries": 2
    },
    "gold_validation_rules": {
      "path": "/content/lakehouse/gold/validation_rules",
      "format": "delta",
      "version": 0,
      "rows": 8,
      "data_files": 1,
      "data_bytes": 2121,
      "log_entries": 2
    },
    "gold_ratecode_summary": {
      "path": "/content/lakehouse/gold/ratecode_summary",
      "format": "delta",
      "version": 0,
      "rows": 7,
      "data_files": 1,
      "data_bytes": 2752,
      "log_entries": 2
    }
  },
  "serving_db": "/content/serving/fraud_serving.db",
  "serving_tables": {
    "anomaly_summary": 11,
    "borough_rollup": 6,
    "hourly_rates": 24,
    "pipeline_runs": 3,
    "sqlite_sequence": 2,
    "top_anomalies": 2000,
    "validation_rules": 8,
    "zone_risk": 76
  },
  "serving_db_bytes": 528384,
  "serving_indexes": [
    "idx_top_anom_conf",
    "idx_top_anom_score",
    "idx_top_anom_types",
    "idx_top_anom_zone",
    "idx_zone_risk_borough",
    "idx_zone_risk_rank",
    "idx_zone_risk_rate"
  ],
  "query_latency_ms": [
    {
      "query": "Headline KPIs",
      "ms": 0.704,
      "rows": 5
    },
    {
      "query": "Top 10 riskiest zones",
      "ms": 0.189,
      "rows": 10
    },
    {
      "query": "Single zone lookup",
      "ms": 0.857,
      "rows": 1
    },
    {
      "query": "Borough comparison",
      "ms": 0.171,
      "rows": 6
    },
    {
      "query": "Hourly profile",
      "ms": 0.155,
      "rows": 24
    },
    {
      "query": "Worst 20 anomalies",
      "ms": 0.209,
      "rows": 20
    },
    {
      "query": "Type A in Manhattan",
      "ms": 1.584,
      "rows": 10
    },
    {
      "query": "Pipeline lineage",
      "ms": 0.103,
      "rows": 3
    }
  ],
  "capabilities_demonstrated": [
    "ACID atomic commits via transaction log",
    "time travel (versionAsOf / timestampAsOf)",
    "MERGE upsert with verified idempotency",
    "restoreToVersion",
    "schema evolution with mergeSchema",
    "partition pruning (measured)",
    "OPTIMIZE compaction",
    "Z-ORDER clustering",
    "VACUUM retention policy (dry run)"
  ],
  "total_lake_bytes": 439083729
}
```