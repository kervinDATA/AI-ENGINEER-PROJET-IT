# ARCHITECTURE REFERENCE [cite: 20]
## Assistant IA sur données métiers (Hors Fabric) [cite: 20]

**Statut** : Référence officielle du projet [cite: 20]  
**Orientation** : Data Engineering first — IA contrôlée [cite: 20]  
**Priorité** : Robustesse, auditabilité, traçabilité [cite: 20]  
**Portée** : Cloud-agnostic, local-first, production-grade [cite: 20]

---

## 1. Objectif du projet [cite: 21]

Construire une **plateforme data & IA fiable, explicable et auditable**, permettant : [cite: 21]

- d’interroger des **données métiers certifiées**, [cite: 21]
- d’obtenir des réponses **factuelles, sourcées et reproductibles**, [cite: 21]
- d’expliquer **a posteriori** toute réponse produite par l’IA. [cite: 21]

L’IA n’est **pas une source de vérité**. [cite: 22]  
Elle est une **couche d’orchestration et de restitution** au-dessus du système data. [cite: 22]

---

## 2. Principes directeurs (non négociables) [cite: 22]

1. **Data First** [cite: 23]  
   Aucune réponse IA sans données propres et gouvernées. [cite: 23]

2. **Zéro hallucination par design** [cite: 23]  
   - Pas de SQL libre [cite: 23]  
   - Pas de réponse sans source ou calcul vérifiable [cite: 23]

3. **Auditabilité complète** [cite: 23]  
   Toute réponse doit être rattachable à : [cite: 23]
   - une version de données (Delta) [cite: 23]
   - une version de documentation [cite: 23]
   - une version de prompt [cite: 23]
   - une exécution déterministe [cite: 23]

4. **Reproductibilité** [cite: 24]  
   Même question + même état du système = même réponse. [cite: 24]

5. **Observabilité native** [cite: 24]  
   Données, pipelines, IA et API sont mesurés. [cite: 24]

6. **Robustesse > Vélocité** [cite: 25]  
   Les choix privilégient la fiabilité long terme. [cite: 25]

---

## 3. Vue d’ensemble de l’architecture [cite: 25]

Le système repose sur **12 briques indépendantes et gouvernées** : [cite: 26]

1. Data Sources & Connectors [cite: 26]  
2. Ingestion incrémentale et idempotente [cite: 26]  
3. Storage Lakehouse (Delta Lake) [cite: 26]  
4. Transformations Silver / Gold [cite: 26]  
5. Qualité & tests data [cite: 26]  
6. Semantic Layer SQL (requêtes préparées) [cite: 26]  
7. Serving Layer (SQL + API) [cite: 26]  
8. Knowledge Layer (documentation métier) [cite: 26]  
9. RAG (retrieval + citations obligatoires) [cite: 26]  
10. LLM Orchestration (policies strictes) [cite: 26]  
11. Observability & Évaluation IA [cite: 26]  
12. Sécurité, CI/CD & Environnements [cite: 26]

---

## 4. Architecture Data (Lakehouse) [cite: 26]

### 4.1 Sources [cite: 26]
- Fichiers (CSV, XLSX, Parquet) [cite: 26]
- Bases relationnelles [cite: 26]
- APIs [cite: 27]
- Logs applicatifs [cite: 27]

### 4.2 Ingestion [cite: 27]
- Jobs Python orchestrés [cite: 27]
- Ingestion **incrémentale** [cite: 27]
- **Idempotence obligatoire** [cite: 27]
- Métadonnées d’ingestion (source, run_id, timestamp) [cite: 27]

Sortie : **Bronze (Delta Lake)** [cite: 27]  
- append-only [cite: 27]  
- immutable [cite: 27]  

### 4.3 Storage [cite: 27]
- Stockage objet S3-compatible [cite: 27]  
  - Local : MinIO [cite: 27]  
  - Prod : S3 / GCS / Azure Blob [cite: 27]
- **Format de référence : Delta Lake** [cite: 27]
- Time Travel activé [cite: 27]

Zones : [cite: 27]
- ronze/ : données brutes [cite: 27]
- silver/ : données nettoyées et typées [cite: 27]
- gold/ : données métier certifiées [cite: 27]

### 4.4 Transformations & Qualité [cite: 27]
- Transformations : [cite: 27]
  - SQL (dbt) [cite: 27]
  - Python (cas complexes) [cite: 27]
- Tests obligatoires : [cite: 27]
  - schéma [cite: 27]
  - nullité [cite: 28]
  - fraîcheur [cite: 28]

**Un test en échec bloque le pipeline.** [cite: 28]

### 4.5 Orchestration [cite: 28]
- Orchestrateur **obligatoire dès le départ** [cite: 28]
- Recommandé : **Dagster** [cite: 28]
- Dépendances explicites [cite: 28]
- Replays contrôlés [cite: 28]

---

## 5. Semantic Layer (SQL gouverné) [cite: 28]

### Principe [cite: 28]
Le LLM **ne génère jamais de SQL libre**. [cite: 28]

### Implémentation [cite: 29]
- Catalogue de requêtes préparées [cite: 29]
- Paramètres contrôlés [cite: 29]
- Accès **uniquement** aux tables Gold [cite: 29]
- Tests unitaires obligatoires [cite: 29]

Exemples conceptuels : [cite: 29]
- get_ticket_count(status, start_date, end_date) [cite: 29]
- get_sla_rate(service, period) [cite: 29]

Objectifs : [cite: 29]
- Zéro erreur de jointure [cite: 29]
- Résultats auditables [cite: 29]
- Reproductibilité [cite: 29]

---

## 6. Knowledge Layer (Documentation métier) [cite: 29]

### Rôle [cite: 29]
Source de vérité textuelle **indépendante des données**. [cite: 29]

### Contenu [cite: 30]
- Définitions métier validées [cite: 30]
- Règles de calcul [cite: 30]
- Glossaire [cite: 30]
- Hypothèses [cite: 30]

### Contraintes [cite: 30]
- Markdown versionné [cite: 30]
- Aucune génération automatique [cite: 30]
- Toute réponse textuelle doit référencer cette couche [cite: 30]

---

## 7. RAG (Retrieval Augmented Generation) [cite: 30]

### Indexation [cite: 30]
- Pipeline batch [cite: 30]
- Chunking maîtrisé [cite: 30]
- Métadonnées obligatoires : [cite: 30]
  - source [cite: 30]
  - version [cite: 30]
  - domaine [cite: 30]
  - date [cite: 30]

### Vector DB [cite: 30]
- **Qdrant** (référence projet) [cite: 30]

### Runtime [cite: 30]
- Retrieval top-k [cite: 30]
- Filtres metadata [cite: 30]
- **Citations obligatoires** [cite: 30]
- Absence de document pertinent ? refus de réponse [cite: 30]

---

## 8. LLM Orchestration [cite: 30]

### Rôle [cite: 30]
Le LLM est un **orchestrateur**, pas une base de connaissance. [cite: 30]

### Contraintes [cite: 31]
- Gateway unique [cite: 31]
- Prompt system versionné [cite: 31]
- Température maîtrisée [cite: 31]
- “Je ne sais pas” explicite [cite: 31]
- Interdiction de répondre sans : [cite: 31]
  - résultat SQL validé [cite: 31]
  - ou sources RAG valides [cite: 31]

---

## 9. API & Exposition [cite: 31]

- Framework : **FastAPI** [cite: 31]
- Endpoints techniques : [cite: 31]
  - /chat [cite: 31]
  - /search [cite: 31]
  - /sql [cite: 31]
  - /health [cite: 31]
  - /ready [cite: 31]
  - /metrics [cite: 31]

La séparation technique est **obligatoire**, même si l’UX est unifiée. [cite: 32]

---

## 10. Observabilité & Évaluation IA [cite: 32]

### Observabilité [cite: 32]
- Logs pipelines data [cite: 32]
- Metrics API (latence, erreurs) [cite: 32]
- Metrics RAG (hit rate, refus) [cite: 32]
- Traces LLM (prompt, contexte, coût) [cite: 32]

### Évaluation IA (bloquante) [cite: 32]
- **Golden Questions métier** [cite: 32]
- **RAGAS / DeepEval** [cite: 32]
- Échec ? déploiement interdit [cite: 32]

---

## 11. Sécurité & Environnements [cite: 32]

### Principes [cite: 32]
- Même code partout [cite: 32]
- Configuration par variables d’environnement [cite: 32]
- Secrets hors Git [cite: 32]
- Staging = miroir de prod [cite: 32]

### Environnements [cite: 32]
- local [cite: 32]
- staging [cite: 32]
- prod [cite: 32]

---

## 12. Minimum Production Baseline (MPB) [cite: 32]

Le projet est considéré **production-ready** uniquement si : [cite: 33]

- Delta Lake opérationnel [cite: 33]
- Orchestrateur en place [cite: 33]
- Semantic Layer SQL actif [cite: 33]
- RAG avec citations obligatoires [cite: 33]
- Tests data & IA bloquants [cite: 33]
- Observabilité minimale [cite: 33]
- Reproductibilité complète [cite: 33]

Sinon ? **POC**, pas MVP. [cite: 33]

---

## 13. Positionnement du projet [cite: 33]

Ce projet n’est pas : [cite: 33]
- un chatbot [cite: 33]
- une démo LLM [cite: 33]
- un POC exploratoire [cite: 33]

C’est : [cite: 33]

> **Une plateforme data gouvernée et auditée, avec une interface IA contrôlée** [cite: 33]

---
