import os
import json
import requests
import unicodedata
from google import genai
from google.genai import types
from sentence_transformers import SentenceTransformer
from data.semantic_layer.catalog import ITSemanticLayer

def strip_accents(text: str) -> str:
    """Supprime les accents d'une chaîne de caractères pour faciliter le matching."""
    return "".join(c for c in unicodedata.normalize('NFD', text) if unicodedata.category(c) != 'Mn')

class ITSupportAgent:
    def __init__(self):
        config_path = os.path.join("data", "agent", "configs", "agent_config.json")
        with open(config_path, "r") as f:
            self.config = json.load(f)
            
        self.model = SentenceTransformer("all-MiniLM-L6-v2")
        self.semantic_layer = ITSemanticLayer()
        self.qdrant_url = "http://localhost:6333"
        
        self.api_key = os.environ.get("GEMINI_API_KEY")
        if self.api_key:
            self.ai_client = genai.Client()
        else:
            self.ai_client = None
        
    def _search_vector_context(self, query: str) -> str:
        query_vector = self.model.encode(query).tolist()
        collection_name = self.config["tools"]["vector_search"]["collection"]
        limit = self.config["tools"]["vector_search"]["top_k"]
        
        url = f"{self.qdrant_url}/collections/{collection_name}/points/search"
        payload = {"vector": query_vector, "limit": limit, "with_payload": True}
        
        try:
            response = requests.post(url, json=payload)
            response.raise_for_status()
            results = response.json().get("result", [])
        except Exception as e:
            return f"Erreur recherche vectorielle : {str(e)}"
        
        if not results:
            return "Aucun incident similaire trouve."
            
        context_blocks = []
        for point in results:
            p = point.get("payload", {})
            context_blocks.append(
                f"- Ticket {p.get('ticket_id', point.get('id'))} [{p.get('category')} - {p.get('priority')}]: {p.get('description')} "
                f"(Resolut en {p.get('resolution_time_min', 0)} min)"
            )
        return "\n".join(context_blocks)

    def answer_question(self, user_query: str, force_category: str = None) -> str:
        # Normalisation de la requête pour éviter les pièges d'accents
        normalized_query = strip_accents(user_query.lower())
        
        vector_context = self._search_vector_context(user_query)
        
        # Routage intelligent et robuste
        category = force_category
        if not category:
            mapping = {"reseau": "Reseau", "materiel": "Materiel", "logiciel": "Logiciel", "securite": "Securite"}
            for keyword, official_cat in mapping.items():
                if keyword in normalized_query:
                    category = official_cat
                    break
                    
        if category:
            semantic_context = self.semantic_layer.get_performance_by_category(category)
        else:
            semantic_context = self.semantic_layer.get_critical_sla_alerts()
            
        if self.ai_client:
            try:
                llm_config = types.GenerateContentConfig(
                    temperature=self.config["llm_params"]["temperature"],
                    max_output_tokens=self.config["llm_params"]["max_tokens"],
                    system_instruction=self.config["system_prompt"]
                )
                prompt_content = (
                    f"CONTEXTE STRUCTURÉ (Couche Sémantique) :\n{semantic_context}\n\n"
                    f"CONTEXTE HISTORIQUE (Qdrant) :\n{vector_context}\n\n"
                    f"QUESTION UTILISATEUR :\n{user_query}"
                )
                response = self.ai_client.models.generate_content(
                    model='gemini-2.5-flash', contents=prompt_content, config=llm_config
                )
                return response.text
            except Exception as e:
                return f"[ERREUR API] : {str(e)}"
        else:
            return (
                f"### [MODE DEMO] Prompt Hybride Construit avec Succès\n"
                f"**Routage sémantique détecté :** Categorie `{category if category else 'Globale'}`\n\n"
                f"**1. DONNÉES COUCHE SÉMANTIQUE (DuckDB) :**\n{semantic_context}\n\n"
                f"**2. DONNÉES RECHERCHE VECTORIELLE (Qdrant) :**\n{vector_context}"
            )
