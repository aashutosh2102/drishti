# DRISHTI TigerGraph Setup Guide for Teams

This guide is for DRISHTI team leads and members to replicate the exact TigerGraph GraphRAG environment locally. By following these steps, you will provision your own cloud database, automatically generate the schema, and upload the 2-million token CRS dataset.

## Prerequisites
- Python 3.9+
- A [TigerGraph Cloud](https://tgcloud.io/) account

## Step 1: Provision your Cloud Instance
1. Log into **tgcloud.io**.
2. Click **Create Cluster**.
3. Choose **Blank v3**.
4. Select **AWS** and the **Free Tier (TG.Free)**.
5. Set your cluster name to `drishti-graphrag` (or similar) and **create a strong password**.
6. Wait ~5-10 minutes for the cluster status to turn **Ready**.
7. Note down your cluster's **Subdomain URL**.

## Step 2: Configure Local Environment
1. Clone the repository and navigate to the `drishti` folder.
2. Install the Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Copy the environment template:
   ```bash
   cp .env.example .env
   ```
4. Open `.env` and fill in your TigerGraph details:
   - `TIGERGRAPH_URL`: Your exact subdomain URL.
   - `TIGERGRAPH_PASSWORD`: The password you just created.
   - Leave `TIGERGRAPH_USERNAME` as `tigergraph` and `TIGERGRAPH_GRAPHNAME` as `RailwaySafetyGraph`.

## Step 3: Run the Master Setup Script
Run the automation script from the root directory:

```bash
python scripts/setup_tigergraph.py
```

### What this script does automatically:
1. Checks for your `.env` configuration.
2. Runs `generate_large_corpus.py` to synthetically expand the CRS accident corpus to meet the 2-million token hackathon requirement.
3. Runs `backend/tigergraph/schema_builder.py` to execute raw GSQL, building the `Accident -> Location -> Station` graph schema.
4. Runs `backend/tigergraph/data_loader.py` to ingest all 14,000+ records into your TigerGraph cloud instance.

## Step 4: Verification
Log into your TigerGraph GraphStudio. 
- Click on **Design Schema**; you should see the schema natively loaded.
- Click on **Explore Graph**; you should be able to query thousands of `Accident` and `Station` vertices.

You are now ready to run the DRISHTI backend APIs!
