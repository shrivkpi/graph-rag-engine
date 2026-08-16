import os
import logging
from dotenv import load_dotenv

# Configure basic logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

load_dotenv()

class Settings:
    NEO4J_URI: str = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    NEO4J_USERNAME: str = os.getenv("NEO4J_USERNAME", "neo4j")
    NEO4J_PASSWORD: str = os.getenv("NEO4J_PASSWORD", "password")
    NEO4J_DATABASE: str = os.getenv("NEO4J_DATABASE", "neo4j")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    
    # Graph & Vector Store Constants
    VECTOR_INDEX_NAME: str = "chunk_vector_index"
    VECTOR_NODE_LABEL: str = "Chunk"
    VECTOR_SOURCE_PROPERTY: str = "text"
    VECTOR_EMBEDDING_PROPERTY: str = "textEmbedding"
    EMBEDDING_MODEL: str = "text-embedding-3-small"

    @classmethod
    def validate(cls):
        if not cls.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is missing from environment variables.")

settings = Settings()
settings.validate()