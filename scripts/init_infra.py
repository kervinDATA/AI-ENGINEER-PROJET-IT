import os
import boto3
from botocore.client import Config

def init_storage():
    print("==================================================")
    print("   INITIALISATION DU STOCKAGE LOCAL (MINIO)       ")
    print("==================================================")
    
    # Configuration du client S3 pour pointer vers notre conteneur MinIO local
    s3 = boto3.client(
        's3',
        endpoint_url='http://localhost:9000',
        aws_access_key_id='minio_admin',
        aws_secret_access_key='minio_password',
        config=Config(signature_version='s3v4'),
        region_name='us-east-1'
    )
    
    buckets = ['project-bronze', 'project-silver', 'project-gold']
    
    for bucket in buckets:
        try:
            # Verifier si le bucket existe deja
            s3.head_bucket(Bucket=bucket)
            print(f"[OK] Le bucket '{bucket}' existe deja.")
        except Exception:
            # Si le bucket n'existe pas, on le cree
            try:
                s3.create_bucket(Bucket=bucket)
                print(f"[CREATION] Bucket '{bucket}' cree avec succes.")
            except Exception as e:
                print(f"[ERREUR] Impossible de creer le bucket '{bucket}': {e}")

if __name__ == "__main__":
    init_storage()
