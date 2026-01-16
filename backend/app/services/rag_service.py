from typing import List, Dict
from sqlalchemy.orm import Session
from openai import OpenAI
from qdrant_client.models import Filter, FieldCondition, MatchValue

from app.core.config import settings
from app.core.qdrant import get_qdrant_client
from app.models.document import Document


class RAGService:
    def __init__(self, db: Session):
        self.db = db
        self.qdrant = get_qdrant_client()
        self.openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)
    
    async def query(self, user_id: int, query: str, top_k: int = 5) -> Dict:
        """
        Perform RAG query:
        1. Generate embedding for query
        2. Search similar vectors in Qdrant
        3. Retrieve context
        4. Generate answer using LLM
        """
        # Generate query embedding
        query_embedding = self._generate_embedding(query)
        
        # Search vectors with user filter
        search_results = self.qdrant.search(
            collection_name=settings.QDRANT_COLLECTION,
            query_vector=query_embedding,
            query_filter=Filter(
                must=[
                    FieldCondition(
                        key="user_id",
                        match=MatchValue(value=user_id)
                    )
                ]
            ),
            limit=top_k
        )
        
        # Extract context and sources
        contexts = []
        sources = []
        
        for result in search_results:
            contexts.append(result.payload["text"])
            
            # Get document info
            doc_id = result.payload["document_id"]
            document = self.db.query(Document).filter(Document.id == doc_id).first()
            
            sources.append({
                "document_id": doc_id,
                "filename": document.original_filename if document else "Unknown",
                "text": result.payload["text"],
                "score": result.score
            })
        
        # Generate answer using LLM
        if not contexts:
            return {
                "answer": "I couldn't find any relevant information in your documents to answer this question.",
                "sources": [],
                "tokens_used": 0
            }
        
        context_text = "\n\n".join(contexts)
        answer, tokens_used = self._generate_answer(query, context_text)
        
        return {
            "answer": answer,
            "sources": sources,
            "tokens_used": tokens_used
        }
    
    def _generate_embedding(self, text: str) -> List[float]:
        """Generate embedding using OpenAI"""
        response = self.openai_client.embeddings.create(
            model=settings.OPENAI_EMBEDDING_MODEL,
            input=text
        )
        return response.data[0].embedding
    
    def _generate_answer(self, query: str, context: str) -> tuple[str, int]:
        """Generate answer using OpenAI with context"""
        system_prompt = """You are a helpful assistant that answers questions based on the provided context.
        If the context doesn't contain enough information to answer the question, say so.
        Always base your answers on the provided context."""
        
        user_prompt = f"""Context:
{context}

Question: {query}

Answer:"""
        
        response = self.openai_client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=500
        )
        
        answer = response.choices[0].message.content
        tokens_used = response.usage.total_tokens
        
        return answer, tokens_used
