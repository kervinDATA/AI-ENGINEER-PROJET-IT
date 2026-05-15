import os
import json
import pytest
from data.ingestion.jobs.ingest_source import load_config, generate_mock_data

def test_source_config_structure():
    """Valide que le fichier de configuration existe et possede la structure requise."""
    config = load_config()
    assert config is not None
    assert "ingestion_settings" in config
    assert config["ingestion_settings"]["target_bucket"] == "project-bronze"
    assert config["ingestion_settings"]["prefix"] == "raw_interactions"

def test_generated_mock_data_schema():
    """Valide que les donnees generees respectent le schema de production requis."""
    records = generate_mock_data()
    assert len(records) == 10
    
    # Verification du premier enregistrement comme echantillon du schema
    sample = records[0]
    required_keys = ["interaction_id", "user_id", "timestamp", "prompt", "response", "model", "usage"]
    for key in required_keys:
        assert key in sample, f"La cle obligatoire '{key}' est manquante dans les donnees d'ingestion."
        
    # Verification de la structure imbriquee des metriques de tokens
    assert "total_tokens" in sample["usage"]
