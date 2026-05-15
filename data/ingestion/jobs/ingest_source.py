import os
import json
import uuid
from datetime import datetime
import boto3
from botocore.client import Config

def load_config():
    config_path = os.path.join("data", "ingestion", "configs", "source_config.json")
    with open(config_path, "r") as f:
        return json.load(f)

def generate_mock_it_data():
    # Simulation de 10 tickets d'incidents pour la gestion du parc IT
    mock_tickets = [
        {"category": "Reseau", "priority": "Critique", "res_min": 45, "desc": "Coupure totale du switch principal de l'etage 2"},
        {"category": "Materiel", "priority": "Moyenne", "res_min": 120, "desc": "Ecran defectueux et scintillement sur le poste de travail"},
        {"category": "Logiciel", "priority": "Basse", "res_min": 30, "desc": "Demande de mise a jour du navigateur Chrome"},
        {"category": "Securite", "priority": "Critique", "res_min": 15, "desc": "Tentative de connexion suspecte detectee sur le compte administrateur"},
        {"category": "Materiel", "priority": "Haute", "res_min": 180, "desc": "Le PC portable de la direction ne demarre plus"},
        {"category": "Reseau", "priority": "Moyenne", "res_min": 60, "desc": "Lenteurs extremes constatatees sur le reseau Wi-Fi invite"},
        {"category": "Logiciel", "priority": "Haute", "res_min": 90, "desc": "Erreur critique de base de donnees sur l'application ERP"},
        {"category": "Reseau", "priority": "Basse", "res_min": 15, "desc": "Changement de cable Ethernet pour un poste fixe"},
        {"category": "Logiciel", "priority": "Moyenne", "res_min": 45, "desc": "Impossible de synchroniser la boite mail Outlook"},
        {"category": "Materiel", "priority": "Basse", "res_min": 10, "desc": "Remplacement des piles de la souris sans fil"}
    ]
    
    return [
        {
            "ticket_id": f"it-tkt-{i:03d}",
            "tech_id": f"tech_10{i%5 + 1}",
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "category": tkt["category"],
            "priority": tkt["priority"],
            "resolution_time_min": tkt["res_min"],
            "description": tkt["desc"]
        }
        for i, tkt in enumerate(mock_tickets, start=1)
    ]

def run_ingestion():
    print("==================================================")
    print("   LANCEMENT DU PIPELINE D'INGESTION IT (BRONZE)  ")
    print("==================================================")
    
    # 1. Chargement de la configuration
    config = load_config()
    bucket_target = config["ingestion_settings"]["target_bucket"]
    prefix = config["ingestion_settings"]["prefix"]
    
    # 2. Generation des donnees brutes IT
    data = generate_mock_it_data()
    
    # 3. Preparation du fichier local temporaire au format JSONL
    filename = f"it_tickets_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jsonl"
    temp_path = os.path.join("data", "ingestion", "jobs", filename)
    
    with open(temp_path, "w") as f:
        for record in data:
            f.write(json.dumps(record) + "\n")
    print(f"[LOCAL] Fichier temporaire cree : {temp_path}")
    
    # 4. Upload vers le stockage de donnees (MinIO)
    s3 = boto3.client(
        's3',
        endpoint_url='http://localhost:9000',
        aws_access_key_id='minio_admin',
        aws_secret_access_key='minio_password',
        config=Config(signature_version='s3v4'),
        region_name='us-east-1'
    )
    
    object_key = f"{prefix}/{filename}"
    try:
        s3.upload_file(temp_path, bucket_target, object_key)
        print(f"[MINIO] Importation reussie dans '{bucket_target}' sous la cle '{object_key}'")
        
        # Nettoyage du fichier local apres un upload reussi
        os.remove(temp_path)
        print("[NETTOYAGE] Fichier temporaire local supprime.")
        print("==================================================")
    except Exception as e:
        print(f"[ERREUR] Echec du transfert vers MinIO : {e}")

if __name__ == "__main__":
    run_ingestion()
