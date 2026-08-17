# Graph Retrieval-Augmented Generation Engine

A beginner-friendly **Retrieval-Augmented Generation (RAG)** system built around an IIT Bombay course knowledge graph. The project combines **Neo4j**, **Hugging Face sentence embeddings**, and the **Gemini API** to retrieve relevant course information and generate context-aware answers.

The project also implements **Cypher-based graph retrieval** for querying prerequisite relationships.

---

## Overview

Traditional RAG systems typically rely on semantic similarity to retrieve relevant documents. This project explores how a **graph database** can complement semantic retrieval by representing relationships between courses, prerequisites, and topics.

The current system supports two retrieval mechanisms:

1. **Vector-based semantic retrieval** using course embeddings
2. **Graph-based retrieval** using Cypher queries over course relationships

The retrieved information can then be passed to **Gemini** to generate a natural-language response.

### Current Architecture

```text
                         User Question
                              |
                              v
                     Sentence Transformer
                              |
                              v
                       Query Embedding
                              |
                              v
                    +-------------------+
                    |   Neo4j AuraDB    |
                    |                   |
                    | Vector Index      |
                    | Course Graph      |
                    +---------+---------+
                              |
                    Relevant Course Data
                              |
                              v
                         Gemini API
                              |
                              v
                       Generated Answer
```

Graph queries can independently traverse relationships such as:

```text
Course --PREREQUISITE--> Course
Course --COVERS-------> Topic
```

---

## Features

- Built a **course knowledge graph** using Neo4j
- Stored course, prerequisite, and topic relationships as graph structures
- Generated **384-dimensional embeddings** using `all-MiniLM-L6-v2`
- Stored course embeddings directly in Neo4j
- Implemented **vector similarity search** using a Neo4j vector index
- Implemented **Cypher-based graph retrieval** for prerequisite queries
- Integrated the **Gemini API** for context-aware answer generation
- Uses **Neo4j AuraDB**, so no local Neo4j installation or Docker setup is required

---

## Tech Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Graph Database | Neo4j AuraDB |
| Graph Query Language | Cypher |
| Embeddings | Hugging Face `all-MiniLM-L6-v2` |
| Vector Search | Neo4j Vector Index |
| LLM | Google Gemini API |
| Data Processing | Pandas |
| Environment Management | `python-dotenv` |

---

## Dataset

The project uses a small curated dataset of IIT Bombay courses.

The dataset currently contains:

- **30 courses**
- **17 prerequisite relationships**
- **65 course-topic relationships**

### Course Schema

Each course contains:

```text
course_code
course_name
department
level
description
topics
```

### Graph Schema

The knowledge graph currently contains:

```text
(:Course)-[:PREREQUISITE]->(:Course)

(:Course)-[:COVERS]->(:Topic)
```

For example:

```text
SC646 --PREREQUISITE--> SC607

SC646 --COVERS--> Optimal Control
SC646 --COVERS--> Optimization
```

The dataset is intentionally small so that the complete pipeline can be understood and reproduced easily.

---

## Project Structure

```text
graph-rag-engine/
│
├── data/
│   ├── courses.csv
│   ├── prerequisites.csv
│   └── course_topics.csv
│
├── src/
│   ├── database.py
│   ├── embeddings.py
│   ├── add_embeddings.py
│   ├── vector_search.py
│   ├── graph_search.py
│   ├── gemini.py
│   └── rag.py
│
├── .env
├── .gitignore
├── main.py
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Clone the repository

```bash
git clone <repository-url>
cd graph-rag-engine
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

On Linux/macOS:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## Neo4j Setup

This project uses **Neo4j AuraDB**, Neo4j's cloud-hosted database, so Docker is not required.

Create a Neo4j AuraDB instance and obtain the connection credentials.

Create a `.env` file in the project root:

```text
NEO4J_URI=neo4j+s://<instance-id>.databases.neo4j.io
NEO4J_USERNAME=<username>
NEO4J_PASSWORD=<password>
NEO4J_DATABASE=<database-name>

GEMINI_API_KEY=<your-gemini-api-key>
```

**Never commit `.env` to GitHub.**

---

## Loading the Knowledge Graph

Place the dataset files inside the `data/` directory:

```text
data/
├── courses.csv
├── prerequisites.csv
└── course_topics.csv
```

Run:

```bash
python main.py
```

This creates the course graph in Neo4j.

The loader creates:

```text
(:Course)
(:Topic)

(:Course)-[:PREREQUISITE]->(:Course)
(:Course)-[:COVERS]->(:Topic)
```

---

## Generating Course Embeddings

Once the graph has been loaded, generate embeddings for every course:

```bash
python src/add_embeddings.py
```

The project uses:

```text
sentence-transformers/all-MiniLM-L6-v2
```

Each course is converted into a textual representation containing its code, name, department, level, and description.

The resulting **384-dimensional embedding** is stored as:

```text
Course.embedding
```

---

## Creating the Vector Index

Run the following Cypher query in Neo4j:

```cypher
CREATE VECTOR INDEX course_embeddings
FOR (c:Course)
ON c.embedding
OPTIONS {
    indexConfig: {
        `vector.dimensions`: 384,
        `vector.similarity_function`: 'cosine'
    }
}
```

You can verify the index using:

```cypher
SHOW VECTOR INDEXES
```

Wait until the index is `ONLINE` before performing vector searches.

---

## Semantic Search

Run:

```bash
python src/vector_search.py
```

The program accepts a natural-language question.

Example:

```text
Ask a question: What courses are useful for learning optimization and control?
```

The query is converted into an embedding and compared against the course embeddings stored in Neo4j.

Example results:

```text
SC646 - Optimal Control
SC607 - Optimisation
AE662 - Applied Optimal Control
AE666 - Adaptive and Learning Control Systems
SC639 - Mathematical Structures for Control
```

This demonstrates **semantic retrieval** rather than simple keyword matching.

---

## Graph Retrieval

The project also supports direct graph retrieval using Cypher.

Run:

```bash
python src/graph_search.py
```

For example:

```text
Enter course code: SC646
```

The graph can return:

```text
Prerequisites:

SC607 - Optimisation
```

This retrieval works by traversing:

```cypher
MATCH (c:Course {code: $code})
      -[:PREREQUISITE]->
      (p:Course)
RETURN c, p
```

This demonstrates how Neo4j can retrieve information based on **relationships**, rather than semantic similarity.

---

## RAG Pipeline

The complete RAG pipeline can be executed using:

```bash
python src/rag.py
```

Example:

```text
Ask a question: What courses are useful for learning optimization and control?
```

The system:

1. Converts the question into an embedding
2. Performs vector similarity search in Neo4j
3. Retrieves the most relevant courses
4. Constructs a context from the retrieved courses
5. Sends the context and question to Gemini
6. Generates a natural-language answer

Conceptually:

```text
User Question
      |
      v
Embedding Model
      |
      v
Neo4j Vector Search
      |
      v
Top-K Relevant Courses
      |
      v
Context Construction
      |
      v
Gemini API
      |
      v
Final Answer
```

---

## Example

### Query

```text
What courses are useful for learning optimization and control?
```

### Retrieved Context

```text
SC646 - Optimal Control
SC607 - Optimisation
AE662 - Applied Optimal Control
AE666 - Adaptive and Learning Control Systems
SC639 - Mathematical Structures for Control
```

### Generated Response

```text
Based on the available course information, the most relevant
courses are:

SC607 - Optimisation
SC646 - Optimal Control
AE662 - Applied Optimal Control

For broader control methods, AE666 and SC639 are also relevant.
```

---

## Graph vs. Vector Retrieval

The project demonstrates two complementary retrieval approaches.

### Vector Retrieval

Useful for conceptual questions:

```text
"What courses are useful for learning optimization and control?"
```

The system retrieves courses based on semantic similarity.

### Graph Retrieval

Useful for relationship-based questions:

```text
"What is the prerequisite for SC646?"
```

Neo4j directly traverses:

```text
SC646
  |
  +-- PREREQUISITE --> SC607
```

This distinction motivates the future development of a **hybrid GraphRAG pipeline**.

---

## Future Improvements

The current implementation is intentionally lightweight. Possible extensions include:

- Combine vector retrieval and graph traversal into a single **hybrid GraphRAG pipeline**
- Implement automatic query routing between semantic and graph retrieval
- Add multi-hop prerequisite traversal
- Use LangChain for retrieval and generation orchestration
- Automatically construct the knowledge graph from course documents
- Add more IIT Bombay courses and richer course metadata
- Add course instructors and departments as graph entities
- Add a conversational interface using Streamlit or Gradio
- Return graph relationships and sources alongside generated answers
- Evaluate vector-only, graph-only, and hybrid retrieval
- Add retrieval and answer-quality metrics

---

## Learning Objectives

This project was built to explore the fundamentals of:

- Knowledge graph modeling
- Neo4j and Cypher
- Vector databases and similarity search
- Text embeddings
- Retrieval-Augmented Generation
- LLM-based response generation
- Combining structured and unstructured retrieval

---

## Disclaimer

The dataset is a small project-oriented representation of IIT Bombay courses and is **not intended to serve as an official course catalogue or prerequisite database**. Some relationships are curated specifically for demonstrating graph retrieval.

For official academic information, refer to IIT Bombay's relevant academic and departmental resources.

The README file for this project has been generated using ChatGPT