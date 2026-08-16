# Graph RAG Engine

A hybrid Knowledge Graph and Vector Retrieval-Augmented Generation (Graph RAG) engine built with **Python**, **LangChain**, and **Neo4j**. 

This system enhances traditional vector search by leveraging structural graph relationships alongside semantic embeddings, enabling more accurate context retrieval for multi-hop queries and document intelligence.

---

## 🚀 Key Features

* **Hybrid Retrieval:** Combines Neo4j vector indexing with Cypher-based graph traversals.
* **Document Chunk Linking:** Preserves sequential and structural hierarchy across document chunks in the graph.
* **Flexible LLM & Embedding Integrations:** Modular architecture supporting OpenAI, Hugging Face local embeddings (`all-MiniLM-L6-v2`), and Groq (`Llama-3`).
* **Containerized Graph Infrastructure:** Pre-configured Docker setup for Neo4j with APOC plugins.

---

## 🛠️ Tech Stack

* **Language:** Python 3.10+
* **Graph Database:** Neo4j (via Docker)
* **Framework:** LangChain (`langchain-core`, `langchain-neo4j`, `langchain-classic`)
* **Embeddings & LLM:** Hugging Face / OpenAI / Groq

---

## 📂 Project Structure

```text
graph-rag-engine/
├── src/
│   ├── config.py          # Environment settings & configuration
│   ├── graph_manager.py   # Neo4j schema & node/edge creation
│   ├── parser.py          # Document parsing and chunking
│   ├── rag_pipeline.py    # Hybrid retrieval and QA chains
│   └── vector_store.py    # Vector index creation and similarity search
├── main.py                # Ingestion and query entry point
├── requirements.txt       # Dependencies
├── .env.example           # Example environment template
└── README.md