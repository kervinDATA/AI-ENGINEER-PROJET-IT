import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from data.semantic_layer.catalog import execute_prepared_query
from data.knowledge_base.index_knowledge import pseudo_embedding, chunk_text_by_sections
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct

app = FastAPI(title="Governed Data & AI Platform API", version="1.0.0")

qdrant_client = QdrantClient(":memory:")
COLLECTION_NAME = "knowledge_layer"

@app.on_event("startup")
def startup_event():
    """Initialise et peuple la base Qdrant au demarrage de l API."""
    qdrant_client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=4, distance=Distance.COSINE),
    )
    md_path = os.path.join("data", "knowledge_base", "ai_policy.md")
    if os.path.exists(md_path):
        chunks = chunk_text_by_sections(md_path)
        points = []
        for idx, chunk in enumerate(chunks):
            vector = pseudo_embedding(chunk["text"])
            points.append(PointStruct(
                id=idx,
                vector=vector,
                payload={"text": chunk["text"], **chunk["metadata"]}
            ))
        qdrant_client.upsert(collection_name=COLLECTION_NAME, points=points)

class QuerySQLRequest(BaseModel):
    query_type: str
    user_id: str = None

class SearchRequest(BaseModel):
    question: str

@app.get("/health")
def health_check():
    """Endpoint de diagnostic technique."""
    return {"status": "healthy", "environment": "local"}

@app.post("/sql")
def route_sql(request: QuerySQLRequest):
    """Endpoint delegue exclusivement au Semantic Layer certifie."""
    result = execute_prepared_query(request.query_type, request.user_id)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result

@app.post("/search")
def route_search(request: SearchRequest):
    """Endpoint de recherche vectorielle pure avec citation obligatoire des sources."""
    query_vector = pseudo_embedding(request.question)
    search_result = qdrant_client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        limit=1
    )
    
    if not search_result.points:
        return {"message": "Je ne sais pas", "sources": []}
        
    best_match = search_result.points[0]
    
    if best_match.score < 0.1:
        return {"message": "Je ne sais pas", "sources": []}
        
    return {
        "content": best_match.payload["text"],
        "sources": {
            "file": best_match.payload["source"],
            "domain": best_match.payload["domain"],
            "section": best_match.payload["section_title"]
        },
        "confidence_score": round(best_match.score, 4)
    }
