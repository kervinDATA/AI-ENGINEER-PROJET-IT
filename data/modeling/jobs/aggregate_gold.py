import os
import json
import io
import pandas as pd
import duckdb
import boto3
from botocore.client import Config

def load_gold_config():
    config_path = os.path.join("data", "modeling", "configs", "gold_config.json")
    with open(config_path, "r") as f:
        return json.load(f)

def get_latest_silver_file(s3_client, bucket):
    """Scan le bucket Silver et retourne la cle du fichier Parquet le plus recent."""
    response = s3_client.list_objects_v2(Bucket=bucket, Prefix="clean_it_tickets/")
    if "Contents" not in response:
        raise FileNotFoundError(f"Aucun fichier propre trouve dans le bucket '{bucket}'")
    
    files = sorted(response["Contents"], key=lambda x: x["LastModified"], reverse=True)
    return files[0]["Key"]

def run_gold_aggregation():
    print("==================================================")
    print("  LANCEMENT DE L'AGREGATION ANALYTIQUE (GOLD)     ")
    print("==================================================")
    
    # 1. Initialisation & Configuration
    config = load_gold_config()
    source_bucket = config["source_bucket"]
    target_bucket = config["target_bucket"]
    sla_thresholds = config["sla_thresholds_min"]
    
    s3 = boto3.client(
        's3',
        endpoint_url='http://localhost:9000',
        aws_access_key_id='minio_admin',
        aws_secret_access_key='minio_password',
        config=Config(signature_version='s3v4'),
        region_name='us-east-1'
    )
    
    # 2. Recuperation du dernier fichier Parquet Silver
    latest_key = get_latest_silver_file(s3, source_bucket)
    print(f"[SILVER] Recuperation du fichier : {latest_key}")
    
    obj = s3.get_object(Bucket=source_bucket, Key=latest_key)
    parquet_data = obj["Body"].read()
    
    # 3. Chargement dans Pandas
    df_silver = pd.read_parquet(io.BytesIO(parquet_data))
    print(f"[PANDAS] {len(df_silver)} tickets prets pour l'analyse SQL.")
    
    # 4. REQUETE ANALYTIQUE AVEC DUCKDB
    # Generation d'une clause CASE WHEN dynamique en SQL basee sur notre fichier de configuration JSON
    case_clauses = []
    for cat, priorities in sla_thresholds.items():
        for prio, limit_min in priorities.items():
            case_clauses.append(f"WHEN category = '{cat}' AND priority = '{prio}' AND resolution_time_min <= {limit_min} THEN 1")
    
    case_statement = "CASE " + " ".join(case_clauses) + " ELSE 0 END"
    
    print("[DUCKDB] Execution du calcul des KPIs de performance IT et SLA...")
    # DuckDB interroge directement la variable locale 'df_silver'
    query = f"""
        WITH evaluated_tickets AS (
            SELECT 
                *,
                {case_statement} as is_sla_respected
            FROM df_silver
        )
        SELECT 
            category,
            COUNT(ticket_id) as total_tickets,
            ROUND(AVG(resolution_time_min), 1) as avg_resolution_time_min,
            SUM(is_sla_respected) as tickets_within_sla,
            ROUND(SUM(is_sla_respected) * 100.0 / COUNT(ticket_id), 2) as sla_compliance_rate_pct
        FROM evaluated_tickets
        GROUP BY category
        ORDER BY sla_compliance_rate_pct ASC
    """
    
    df_gold = duckdb.query(query).to_df()
    print(f"[DUCKDB] Agregation terminee. {len(df_gold)} categories analytiques generees.")
    
    # 5. Exportation vers la zone Gold en format PARQUET
    parquet_buffer = io.BytesIO()
    df_gold.to_parquet(parquet_buffer, index=False, engine='pyarrow')
    parquet_buffer.seek(0)
    
    gold_filename = latest_key.split("/")[-1].replace(".parquet", "_it_performance.parquet")
    gold_key = f"it_analytics/{gold_filename}"
    
    s3.put_object(Bucket=target_bucket, Key=gold_key, Body=parquet_buffer.getvalue())
    print(f"[GOLD] Table analytique sauvegardee dans '{target_bucket}' sous la cle '{gold_key}'")
    print("==================================================")

if __name__ == "__main__":
    run_gold_aggregation()
