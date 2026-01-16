from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

from app.core.config import settings

# Initialize Qdrant client
qdrant_client = QdrantClient(url=settings.QDRANT_URL)


async def init_qdrant():
    """Initialize Qdrant collections"""
    try:
        # Check if collection exists
        collections = qdrant_client.get_collections().collections
        collection_names = [col.name for col in collections]
        
        if settings.QDRANT_COLLECTION not in collection_names:
            # Create collection with embedding dimensions (1536 for text-embedding-3-small)
            qdrant_client.create_collection(
                collection_name=settings.QDRANT_COLLECTION,
                vectors_config=VectorParams(size=1536, distance=Distance.COSINE),
            )
            print(f"Created Qdrant collection: {settings.QDRANT_COLLECTION}")
        else:
            print(f"Qdrant collection already exists: {settings.QDRANT_COLLECTION}")
    except Exception as e:
        print(f"Error initializing Qdrant: {e}")


def get_qdrant_client() -> QdrantClient:
    """Get Qdrant client instance"""
    return qdrant_client
