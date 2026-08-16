from typing import List, Dict, Any
from langchain_neo4j import Neo4jGraph
from src.config import settings, logger

class GraphManager:
    """Manages raw Cypher transactions and graph schema construction."""
    
    def __init__(self):
        try:
            self.graph = Neo4jGraph(
                url=settings.NEO4J_URI,
                username=settings.NEO4J_USERNAME,
                password=settings.NEO4J_PASSWORD,
                database=settings.NEO4J_DATABASE
            )
            self._init_schema()
            logger.info("Successfully connected to Neo4j and initialized schema.")
        except Exception as e:
            logger.error(f"Failed to connect to Neo4j: {e}")
            raise

    def _init_schema(self):
        """Enforces data integrity with unique constraints."""
        self.graph.query("""
            CREATE CONSTRAINT unique_chunk IF NOT EXISTS 
            FOR (c:Chunk) REQUIRE c.chunkId IS UNIQUE
        """)
        self.graph.query("""
            CREATE CONSTRAINT unique_doc IF NOT EXISTS 
            FOR (d:Document) REQUIRE d.docId IS UNIQUE
        """)

    def insert_document_graph(self, chunks: List[Dict[str, Any]]):
        """Ingests chunks and creates hierarchical Document -> Chunk relationships."""
        query = """
        UNWIND $chunks AS chunkParam
        MERGE (d:Document {docId: chunkParam.docId})
          ON CREATE SET d.title = chunkParam.title, d.source = chunkParam.source
        
        MERGE (c:Chunk {chunkId: chunkParam.chunkId})
          ON CREATE SET 
            c.text = chunkParam.text,
            c.section = chunkParam.section,
            c.chunkSeqId = chunkParam.chunkSeqId,
            c.docId = chunkParam.docId
            
        MERGE (c)-[:PART_OF]->(d)
        """
        self.graph.query(query, params={"chunks": chunks})
        logger.info(f"Ingested {len(chunks)} nodes into the graph.")

    def link_sequential_chunks(self, doc_id: str):
        """Creates a NEXT relationship between consecutive chunks to allow window traversal."""
        query = """
        MATCH (c:Chunk {docId: $doc_id})
        WITH c.section AS section, c ORDER BY c.chunkSeqId ASC
        WITH section, collect(c) AS chunk_list
        CALL apoc.nodes.link(chunk_list, "NEXT", {avoidDuplicates: true})
        RETURN section, size(chunk_list) AS linked_count
        """
        results = self.graph.query(query, params={"doc_id": doc_id})
        for res in results:
            logger.info(f"Linked {res['linked_count']} chunks in section: {res['section']}")