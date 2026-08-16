import argparse
import sys
from src.config import logger
from src.parser import DocumentProcessor
from src.graph_manager import GraphManager
from src.vector_store import GraphVectorRetriever
from src.rag_pipeline import GraphQAEngine

def run_ingestion():
    """End-to-End ingestion: Chunk -> Graph Insert -> Link -> Embed."""
    logger.info("Starting ingestion pipeline...")
    
    processor = DocumentProcessor(chunk_size=600, chunk_overlap=100)
    graph_mgr = GraphManager()
    vector_mgr = GraphVectorRetriever()

    # Domain-specific sample dataset
    sample_doc = {
        "abstract": "This document outlines the centroid-twist kinematic model for multi-TurtleBot systems operating under strict no-slip constraints.",
        "methodology": "The ROS2 control framework utilizes a custom 3D-printed hinge mechanism to maintain planar rigidity while allowing vertical compliance.",
        "results": "Validation in Gazebo and hardware trials showed a 16x computational speedup when solving the optimal control path."
    }
    metadata = {"title": "Reconfigurable Multi-TurtleBot System", "source": "Internal Research 2025"}
    doc_id = "ROB-2025-01"

    # Step 1: Parse
    chunks = processor.process_document(doc_id=doc_id, section_data=sample_doc, metadata=metadata)
    
    # Step 2: Build Graph Nodes
    graph_mgr.insert_document_graph(chunks)
    
    # Step 3: Create Sequential Edges
    graph_mgr.link_sequential_chunks(doc_id=doc_id)
    
    # Step 4: Calculate & Store Embeddings natively in Neo4j
    vector_mgr.initialize_vector_store()
    logger.info("Ingestion complete.")

def run_query(question: str, mode: str):
    """Executes a query against the knowledge graph."""
    logger.info(f"Executing '{mode}' query: {question}")
    engine = GraphQAEngine()
    
    try:
        if mode == "semantic":
            chain = engine.get_semantic_qa_chain()
            result = chain({"question": question}, return_only_outputs=True)
            print("\n" + "="*50)
            print("ANSWER:")
            print(result.get("answer"))
            print("\nSOURCES:")
            print(result.get("sources", "None specified"))
            print("="*50 + "\n")
            
        elif mode == "cypher":
            chain = engine.get_structural_qa_chain()
            result = chain.run(question)
            print("\n" + "="*50)
            print("CYPHER ENGINE ANSWER:")
            print(result)
            print("="*50 + "\n")
            
    except Exception as e:
        logger.error(f"Query failed: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Graph RAG Execution Engine")
    parser.add_argument("--ingest", action="store_true", help="Run the data ingestion and embedding pipeline")
    parser.add_argument("--query", type=str, help="Natural language question to ask the system")
    parser.add_argument("--mode", type=str, default="semantic", choices=["semantic", "cypher"], 
                        help="Choose 'semantic' for vector+graph search, or 'cypher' for structured schema search")
    
    args = parser.parse_args()

    if args.ingest:
        run_ingestion()
    elif args.query:
        run_query(args.query, args.mode)
    else:
        parser.print_help()
        sys.exit(1)