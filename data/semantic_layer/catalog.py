import os
import io
import duckdb
import boto3
from botocore.client import Config

class ITSemanticLayer:
    def __init__(self):
        self.s3 = boto3.client(
            's3',
            endpoint_url='http://localhost:9000',
            aws_access_key_id='minio_admin',
            aws_secret_access_key='minio_password',
            config=Config(signature_version='s3v4'),
            region_name='us-east-1'
        )
        self.bucket = "project-gold"
        self._df_gold = self._load_latest_gold()

    def _load_latest_gold(self):
        """Charge en memoire le dernier rapport de performance Gold."""
        response = self.s3.list_objects_v2(Bucket=self.bucket, Prefix="it_analytics/")
        if "Contents" not in response:
            raise FileNotFoundError("Aucune donnee analytique trouvee dans la zone Gold.")
        
        files = sorted(response["Contents"], key=lambda x: x["LastModified"], reverse=True)
        latest_key = files[0]["Key"]
        
        obj = self.s3.get_object(Bucket=self.bucket, Key=latest_key)
        import pandas as pd
        return pd.read_parquet(io.BytesIO(obj["Body"].read()))

    def get_performance_by_category(self, category: str) -> str:
        """Requete gouvernee pour obtenir les KPIs d'une categorie precise."""
        df_local = self._df_gold
        query = f"""
            SELECT total_tickets, avg_resolution_time_min, sla_compliance_rate_pct 
            FROM df_local 
            WHERE LOWER(category) = LOWER('{category}')
        """
        result = duckdb.query(query).to_df()
        if result.empty:
            return f"Aucune donnee pour la categorie '{category}'."
        
        row = result.iloc[0]
        return (f"Categorie: {category} | Volumetrie: {row['total_tickets']} tickets | "
                f"Temps moyen: {row['avg_resolution_time_min']} min | "
                f"Respect SLA: {row['sla_compliance_rate_pct']}%")

    def get_critical_sla_alerts(self) -> str:
        """Identifie les categories en sous-performance (SLA < 85%)."""
        df_local = self._df_gold
        query = """
            SELECT category, sla_compliance_rate_pct 
            FROM df_local 
            WHERE sla_compliance_rate_pct < 85.0
        """
        result = duckdb.query(query).to_df()
        if result.empty:
            return "Toutes les categories respectent les objectifs de SLA (> 85%)."
        
        alerts = [f"- {r['category']} ({r['sla_compliance_rate_pct']}% de conformite)" for _, r in result.iterrows()]
        return "Alerte sous-performance SLA (< 85%) sur les categories suivantes :\n" + "\n".join(alerts)

if __name__ == "__main__":
    print("==================================================")
    print("      TEST DE LA COUCHE SEMANTIQUE GOUVERNEE      ")
    print("==================================================")
    layer = ITSemanticLayer()
    
    # Test 1 : Recuperation ciblee
    print("[TEST 1] Interrogation de la categorie Reseau :")
    print(layer.get_performance_by_category("Reseau"))
    print("-" * 50)
    
    # Test 2 : Analyse des alertes globales
    print("[TEST 2] Verification des alertes de non-conformite SLA :")
    print(layer.get_critical_sla_alerts())
    print("==================================================")
