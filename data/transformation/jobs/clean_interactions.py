import os
import json
import io
import pandas as pd
import boto3
from botocore.client import Config

def load_transform_config():
    config_path = os.path.join("data", "transformation", "configs", "transform_config.json")
    with open(config_path, "r") as f:
        return json.load(f)

def get_latest_bronze_file(s3_client, bucket):
    """Scan le bucket Bronze et retourne la cle du fichier brut le plus recent."""
    response = s3_client.list_objects_v2(Bucket=bucket, Prefix="raw_it_tickets/")
    if "Contents" not in response:
        raise FileNotFoundError(f"Aucun fichier brut trouve dans le bucket '{bucket}'")
    
    # Tri des fichiers par date de derniere modification
    files = sorted(response["Contents"], key=lambda x: x["LastModified"], reverse=True)
    return files[0]["Key"]

def run_transformation():
    print("==================================================")
    print("  LANCEMENT DE L'ANALYSE ET NETTOYAGE IT (SILVER) ")
    print("==================================================")
    
    # 1. Initialisation S3 & Configuration
    config = load_transform_config()
    source_bucket = config["source_bucket"]
    target_bucket = config["target_bucket"]
    
    s3 = boto3.client(
        's3',
        endpoint_url='http://localhost:9000',
        aws_access_key_id='minio_admin',
        aws_secret_access_key='minio_password',
        config=Config(signature_version='s3v4'),
        region_name='us-east-1'
    )
    
    # 2. Recuperation du dernier fichier Bronze
    latest_key = get_latest_bronze_file(s3, source_bucket)
    print(f"[BRONZE] Recuperation du fichier : {latest_key}")
    
    obj = s3.get_object(Bucket=source_bucket, Key=latest_key)
    raw_data = obj["Body"].read().decode("utf-8")
    
    # 3. Chargement dans Pandas (format JSONL line-by-line)
    df = pd.read_json(io.StringIO(raw_data), lines=True)
    print(f"[PANDAS] Donnees chargees : {len(df)} tickets detectes.")
    
    # 4. NETTOYAGE ET DEDUPLICATION
    # Suppression des doublons sur l'ID unique du ticket IT
    df = df.drop_duplicates(subset=[config["cleaning_rules"]["drop_duplicates_by"]])
    
    # Standardisation et forcage des types de donnees
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    for col, dtype in config["schema"]["cast_types"].items():
        df[col] = df[col].astype(dtype)
        
    print("[PANDAS] Nettoyage, normalisation et typage strict termines.")
    
    # 5. Exportation vers la zone Silver en format PARQUET
    # Generation d'un buffer en memoire pour eviter l'ecriture de fichier local temporaire
    parquet_buffer = io.BytesIO()
    df.to_parquet(parquet_buffer, index=False, engine='pyarrow')
    parquet_buffer.seek(0)
    
    silver_filename = latest_key.split("/")[-1].replace(".jsonl", ".parquet")
    silver_key = f"clean_it_tickets/{silver_filename}"
    
    # Push vers MinIO
    s3.put_object(Bucket=target_bucket, Key=silver_key, Body=parquet_buffer.getvalue())
    print(f"[SILVER] Sauvegarde reussie dans '{target_bucket}' sous la cle '{silver_key}'")
    print("==================================================")

if __name__ == "__main__":
    run_transformation()
