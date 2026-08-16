from langchain_neo4j import Neo4jVector
from langchain_openai import OpenAIEmbeddings
from src.config import settings, logger

class GraphVectorRetriever:
    """Manages vector embeddings and Cypher-augmented retrieval."""
    
    def __init__(self):
        self.embeddings = OpenAIEmbeddings(
            openai_api_key=settings.OPENAI_API_KEY, 
            model=settings.EMBEDDING_MODEL
        )
        
        # Cypher query that fetches the matched chunk AND its surrounding chunks
        self.window_retrieval_query = """
        MATCH window=(:Chunk)-[:NEXT*0..1]->(node)-[:NEXT*0..1]->(:Chunk)
        WITH node, score, window ORDER BY length(window) DESC LIMIT 1
        WITH nodes(window) AS chunkList, node, score
        UNWIND chunkList AS chunkRows
        WITH collect(chunkRows.text) AS textList, node, score
        RETURN apoc.text.join(textList, "\n---\n") AS text,
               score,
               node {.docId, .section, .chunkId, source: node.source} AS metadata
        """

    def initialize_vector_store(self):
        """Calculates missing embeddings for the graph nodes."""
        logger.info("Initializing Neo4j Vector Store and calculating embeddings...")
        return Neo4jVector.from_existing_graph(
            embedding=self.embeddings,
            url=settings.NEO4J_URI,
            username=settings.NEO4J_USERNAME,
            password=settings.NEO4J_PASSWORD,
            database=settings.NEO4J_DATABASE,
            index_name=settings.VECTOR_INDEX_NAME,
            node_label=settings.VECTOR_NODE_LABEL,
            text_node_properties=[settings.VECTOR_SOURCE_PROPERTY],
            embedding_node_property=settings.VECTOR_EMBEDDING_PROPERTY,
        )

    def get_retriever(self, top_k: int = 3):
        """Returns a retriever utilizing the sliding window Cypher logic."""
        vector_store = Neo4jVector.from_existing_index(
            embedding=self.embeddings,
            url=settings.NEO4J_URI,
            username=settings.NEO4J_USERNAME,
            password=settings.NEO4J_PASSWORD,
            database=settings.NEO4J_DATABASE,
            index_name=settings.VECTOR_INDEX_NAME,
            text_node_property=settings.VECTOR_SOURCE_PROPERTY,
            retrieval_query=self.window_retrieval_query
        )
        return vector_store.as_retriever(search_kwargs={"k": top_k})