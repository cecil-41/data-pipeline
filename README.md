# Personal QSFA Learning Stack

Build your own end-to-end streaming data pipeline using the same technologies as BMW QSFA — no Kafka subscription required.

## Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  Rate Source    │────▶│  Databricks     │────▶│  Delta Lake     │────▶│  Splunk         │
│  (built-in)     │     │  Spark Streaming│     │  (DBFS)         │     │  (Docker/Cloud) │
└─────────────────┘     └─────────────────┘     └─────────────────┘     └─────────────────┘
```

## Services & Free Tiers

| Service | Free Option |
|---------|-------------|
| Azure Databricks | $200 credit / 30 days — https://azure.microsoft.com/free/ |
| Databricks Community Edition | Free forever (limited, good for notebooks) — https://community.cloud.databricks.com |
| Splunk | Docker free (500 MB/day) or Cloud trial — see below |

---

## Quick Start

### Step 1: Set up Splunk (5 mins)

**Option A: Docker (Recommended)**
```bash
docker-compose up -d splunk
# Wait ~2 minutes, then open http://localhost:8000
# Login: admin / Chang3m3!
```

**Enable HEC:**
1. Settings → Data Inputs → HTTP Event Collector
2. Click **Global Settings** → Enable HEC → Save
3. Click **New Token** → name it `my-hec-token` → Next → Submit
4. Copy the token value — you'll need it in the notebook

**Option B: Splunk Cloud Trial**
- https://www.splunk.com/en_us/download/splunk-cloud.html

---

### Step 2: Set up Databricks (10 mins)

**Option A: Azure Databricks (Full featured)**
1. Create Azure free account: https://azure.microsoft.com/free/
2. Azure Portal → Create resource → "Azure Databricks"
3. Create workspace (Standard tier)
4. Create a cluster:
   - Node type: Standard_DS3_v2
   - Min workers: 0, Max workers: 1
   - Auto-terminate after: 30 minutes

**Option B: Databricks Community Edition (Free forever)**
1. Sign up: https://community.cloud.databricks.com
2. Create a cluster (single-node, any runtime ≥ 12.x)

---

### Step 3: Run the Demo Notebook

1. Upload `notebooks/databricks-splunk-demo.ipynb` to your Databricks workspace
2. Open the notebook and set `SPLUNK_HEC_URL` and `SPLUNK_HEC_TOKEN` in the Config cell
3. Run cells top to bottom — takes about 1 minute end-to-end

---

## Files in This Project

```
data-pipeline/
├── README.md
├── notebooks/
│   └── databricks-splunk-demo.ipynb   # Main demo — Rate Source → Delta Lake → Splunk
├── docker/
│   └── docker-compose.yml             # Local Splunk + Spark stack
└── scripts/
    └── data-generator.py              # Standalone script: generates events → Splunk HEC
```

---

## Verify Your Setup

**Delta table** (in a Databricks cell):
```python
spark.read.format("delta").load("/tmp/sensor_stream_demo").show(10)
```

**Splunk:**
```spl
index="main" sourcetype="sensor_data" earliest=-15m

index="main" status="ALERT" earliest=-15m

| mstats latest("metric_name:sensor_value") WHERE index="main" BY host span=1m
```

---

## Learning Exercises

1. **Basic**: Run the notebook end-to-end, verify data in both Delta and Splunk
2. **Intermediate**: Modify the alert threshold (`> 80`) and add a second Splunk index for alerts
3. **Advanced**: Create a Splunk dashboard with a real-time sensor chart
4. **Expert**: Deploy the notebook as a Databricks Job with a CRON trigger using Asset Bundles

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Splunk HEC 403 | Verify HEC is globally enabled and token has correct index permissions |
| Splunk HEC SSL error | Set `verify=False` in `requests.post` (Docker uses self-signed cert) |
| No data in Splunk | Check HEC is globally enabled in Splunk settings |
| Delta write fails | Ensure cluster has DBR 12+ or Delta Lake installed |

---

## Resources

- [Spark Structured Streaming Guide](https://spark.apache.org/docs/latest/structured-streaming-programming-guide.html)
- [Delta Lake Documentation](https://docs.delta.io/latest/index.html)
- [Splunk HEC Documentation](https://docs.splunk.com/Documentation/Splunk/latest/Data/HECExamples)
- [Databricks Asset Bundles](https://docs.databricks.com/dev-tools/bundles/)
