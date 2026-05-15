import os
import json
import io
import pandas as pd
import boto3
from botocore.client import Config
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from sentence_transformers import SentenceTransformer

def load_vector_config():
    config_path = os.path.join("data", "embeddings", "configs", "vector_config.json")
    with open(config_path, "r") as f:
        return json.load(f)

def get_latest_silver_file(s3_client, bucket):
    response = s3_client.list_objects_v2(Bucket=bucket, Prefix="clean_it_tickets/")
    if "Contents" not in response:
        raise FileNotFoundError(f"Aucun fichier propre trouve dans le bucket '{bucket}'")
    
    files = sorted(response["Contents"], key=lambda x: x["LastModified"], reverse=True)
    return files[0]["Key"]

def run_vector_indexing():
    print("==================================================")
    print("   LANCEMENT DE L'INDEXATION VECTORIELLE (QDRANT) ")
    print("==================================================")
    
    # 1. Configuration et Connexions
    config = load_vector_config()
    collection_name = config["collection_name"]
    
    s3 = boto3.client(
        's3',
        endpoint_url='http://localhost:9000',
        aws_access_key_id='minio_admin',
        aws_secret_access_key='minio_password',
        config=Config(signature_version='s3v4'),
        region_name='us-east-1'
    )
    
    qdrant = QdrantClient(url="http://localhost:6333")
    
    # 2. Recuperation des donnees Silver
    latest_key = get_latest_silver_file(s3, "project-silver")
    print(f"[SILVER] Recuperation du fichier : {latest_key}")
    obj = s3.get_object(Bucket="project-silver", Key=latest_key)
    df_silver = pd.read_parquet(io.BytesIO(obj["Body"].read()))
    print(f"[PANDAS] {len(df_silver)} tickets charges pour la vectorisation.")
    
    # 3. Initialisation du Modele d'Embedding (Local)
    print(f"[EMBEDDING] Chargement du modele : {config['embedding_model']}...")
    model = SentenceTransformer(config['embedding_model'])
    
    # 4. Preparation de la Collection Qdrant
    print(f"[QDRANT] Verification/Creation de la collection '{collection_name}'...")
    qdrant.recreate_collection(
        collection_name=collection_name,
        vectors_config=VectorParams(size=config["vector_size"], distance=Distance.COSINE),
    )
    
    # 5. Generation des Embeddings et Insertion par batch
    print("[QDRANT] Vectorisation des descriptions et preparation des points...")
    points = []
    
    # On genere les embeddings sur la liste complete des descriptions
    descriptions = df_silver["description"].tolist()
    embeddings = model.encode(descriptions, show_progress_bar=False)
    
    for idx, row in df_silver.iterrows():
        # Conversion du timestamp pandas en string ISO pour Qdrant
        timestamp_str = row["timestamp"].isoformat() if hasattr(row["timestamp"], "isoformat") else str(row["timestamp"])
        
        payload = {
            "ticket_id": str(row["ticket_id"]),
            "tech_id": str(row["tech_id"]),
            "timestamp": timestamp_str,
            "category": str(row["category"]),
            "priority": str(row["priority"]),
            "resolution_time_min": int(row["resolution_time_min"]),
            "description": str(row["description"])
        }
        
        points.append(
            PointStruct(
                id=idx + 1,  # Identifiant numerique simple pour le point Qdrant
                vector=embeddings[idx].tolist(),
                payload=payload
            )
        )
        
    # Envoi massif dans Qdrant
    qdrant.upsert(collection_name=collection_name, wait=True, points=points)
    print(f"[OK] {len(points)} vecteurs inseres avec succes dans Qdrant.")
    print("==================================================")

if __name__ == "__main__":
    run_vector_indexing()
