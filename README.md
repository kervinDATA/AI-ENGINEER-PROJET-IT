# 🤖 Assistant Analytique & Support IT — RAG Hybride Gouverné (ITSM)

Ce dépôt contient le code d'une **Plateforme Data & IA de niveau Production** dédiée à la gestion et à l'analyse des incidents du parc informatique (ITSM). 

L'application résout le problème des hallucinations des modèles de langage (LLM) en combinant la rigueur analytique d'un Data Lakehouse et la flexibilité d'une recherche sémantique vectorielle.

## 🏗️ Architecture du Système

L'application repose sur un écosystème découplé en couches étanches :
1. **Stockage S3-Compatible (MinIO) :** Héberge l'architecture Medallion. Les données transitent de la zone **Bronze** (fichiers `.jsonl` bruts) à la zone **Silver** (fichiers `.parquet` nettoyés et typés par Pandas) jusqu'à la zone **Gold** (rapports de performance).
2. **Moteur Analytique (DuckDB) & Couche Sémantique :** Calcule de manière déterministe et certifiée les indicateurs clés (SLA, volumétrie, temps moyen de résolution). Le LLM n'écrit aucun SQL libre et consomme des chiffres pré-calculés incontestables.
3. **Base Vectorielle (Qdrant) :** Indexe les représentations sémantiques (384 dimensions générées par `all-MiniLM-L6-v2`) des descriptions des pannes pour retrouver les incidents similaires passés.
4. **Orchestration LLM :** Fusionne les contextes SQL et vectoriels dans un prompt hermétique et interroge **Gemini 2.5 Flash** à température très basse (`0.1`) pour générer une restitution factuelle et professionnelle.

## 📁 Structure du Projet

```text
AI ENGINEER PROJET IT/
├── data/
│   ├── agent/
│   │   ├── configs/
│   │   │   └── agent_config.json      # Configuration du prompt système et du LLM
│   │   ├── app.py                     # Interface Web utilisateur (Streamlit)
│   │   └── orchestrator.py            # Cœur logique de l'agent RAG Hybride
│   ├── embeddings/
│   │   ├── configs/vector_config.json
│   │   └── jobs/index_silver.py       # Pipeline de vectorisation vers Qdrant
│   ├── ingestion/
│   │   ├── configs/source_config.json
│   │   └── jobs/ingest_source.py      # Pipeline d'ingestion des tickets bruts
│   ├── modeling/
│   │   ├── configs/gold_config.json
│   │   └── jobs/aggregate_gold.py     # Pipeline d'agrégation analytique (DuckDB)
│   ├── semantic_layer/
│   │   └── catalog.py                 # Couche Sémantique (Requêtes préparées)
│   └── transformation/
│       ├── configs/transform_config.json
│       └── jobs/clean_interactions.py # Pipeline de nettoyage des données (Pandas)
├── infra/
│   └── docker/
│       └── docker-compose.yml         # Orchestration locale MinIO + Qdrant
└── README.md
