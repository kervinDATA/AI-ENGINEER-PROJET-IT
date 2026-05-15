import os
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct

def chunk_text_by_sections(file_path):
    """Decoupe le fichier Markdown par section (titres ##)."""
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
        
    sections = content.split("## ")
    chunks = []
    
    for section in sections[1:]:
        full_chunk = "## " + section
        title = section.split("\n")[0]
        chunks.append({
            "text": full_chunk,
            "metadata": {
                "source": os.path.basename(file_path),
                "domain": "ai_governance",
                "section_title": title.strip()
            }
        })
    return chunks

def pseudo_embedding(text):
    """Genere un vecteur de dimension 4 base sur la presence de mots-cles critiques."""
    text_lower = text.lower()
    v1 = 1.0 if "tarification" in text_lower or "tokens" in text_lower else 0.0
    v2 = 1.0 if "seuil" in text_lower or "alerte" in text_lower or "blocage" in text_lower else 0.0
    v3 = 1.0 if "refus" in text_lower or "sais pas" in text_lower else 0.0
    v4 = 1.0 if "gpt-4o" in text_lower or "modele" in text_lower else 0.0
    
    return [v1, v2, v3, v4]

def run_indexing():
    print("==================================================")
    print("  LANCEMENT DE L INDEXATION VECTORIELLE (QDRANT)  ")
    print("==================================================")
    
    # 1. Initialisation du client Qdrant Local-first
    client = QdrantClient(":memory:")
    collection_name = "knowledge_layer"
    
    if client.collection_exists(collection_name):
        client.delete_collection(collection_name)
        
    client.create_collection(
        collection_name=collection_name,
        vectors_config=VectorParams(size=4, distance=Distance.COSINE),
    )
    print(f"[QDRANT] Collection '{collection_name}' creee avec succes.")
    
    # 2. Chunking du document
    md_path = os.path.join("data", "knowledge_base", "ai_policy.md")
    chunks = chunk_text_by_sections(md_path)
    print(f"[PROCESS] Document decoupe en {len(chunks)} morceaux pertinents.")
    
    # 3. Insertion
    points = []
    for idx, chunk in enumerate(chunks):
        vector = pseudo_embedding(chunk["text"])
        
        points.append(PointStruct(
            id=idx,
            vector=vector,
            payload={"text": chunk["text"], **chunk["metadata"]}
        ))
        print(f" -> Chunk {idx} vectorise : {vector} | Section: {chunk['metadata']['section_title']}")
        
    client.upsert(collection_name=collection_name, points=points)
    print(f"[QDRANT] Insertion reussie de {len(points)} points.")
    
    # 4. Simulation de recherche (Retrieval avec la signature corrigee 'query=...')
    print("\n[TEST RETRIEVAL] Simulation d'une question utilisateur sur les alertes...")
    query_vector = pseudo_embedding("Quand est-ce que mon compte est bloque ou en alerte ?")
    
    search_result = client.query_points(
        collection_name=collection_name,
        query=query_vector,
        limit=1
    )
    
    if search_result.points:
        best_match = search_result.points[0]
        print(f" MORCEAU LE PLUS PROCHE TROUVE (Score: {best_match.score}) :")
        print(best_match.payload["text"])
    print("==================================================")

if __name__ == "__main__":
    run_indexing()
