from langchain_openai import ChatOpenAI
from langchain_classic.chains import RetrievalQAWithSourcesChain
from langchain_neo4j import GraphCypherQAChain
from langchain_core.prompts import PromptTemplate
from src.config import settings, logger
from src.graph_manager import GraphManager
from src.vector_store import GraphVectorRetriever

class GraphQAEngine:
    """Orchestrates the Langchain QA pipelines."""
    
    def __init__(self):
        self.graph_mgr = GraphManager()
        self.vector_store = GraphVectorRetriever()
        self.llm = ChatOpenAI(
            temperature=0, 
            model_name="gpt-4o", 
            openai_api_key=settings.OPENAI_API_KEY
        )

    def get_semantic_qa_chain(self):
        """Standard semantic QA enhanced by Graph-Window Context."""
        logger.info("Building Semantic Hybrid QA Chain...")
        retriever = self.vector_store.get_retriever(top_k=3)
        return RetrievalQAWithSourcesChain.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=retriever
        )

    def get_structural_qa_chain(self):
        """Allows natural language to query the rigid graph schema via Cypher."""
        logger.info("Building Structural Cypher QA Chain...")
        template = """Task: Generate Cypher statement to query a graph database.
Schema:
{schema}

Rules:
1. Use ONLY provided relationship types and properties.
2. Return ONLY the raw Cypher query, no markdown formatting or explanations.
3. If unsure, do not guess relationship names.

Question: {question}"""
        
        prompt = PromptTemplate(input_variables=["schema", "question"], template=template)
        return GraphCypherQAChain.from_llm(
            llm=self.llm,
            graph=self.graph_mgr.graph,
            cypher_prompt=prompt,
            verbose=True,
            validate_cypher=True
        )