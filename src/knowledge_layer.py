import os
import asyncio
from lightrag import LightRAG, QueryParam
from lightrag.llm.ollama import ollama_model_complete, ollama_embed
from lightrag.utils import EmbeddingFunc

# Workspace for LightRAG data (GraphDB, VectorDB, etc.)
WORKING_DIR = "../data/graph/lightrag_workspace"

if not os.path.exists(WORKING_DIR):
    os.mkdir(WORKING_DIR)

rag = None

def get_rag():
    global rag
    if rag is None:
        rag = LightRAG(
            working_dir=WORKING_DIR,
            llm_model_func=ollama_model_complete,
            llm_model_name="llama3.1:8b",
            llm_model_kwargs={"host": "http://localhost:11434", "options": {"num_ctx": 32768}},
            embedding_func=EmbeddingFunc(
                embedding_dim=1024, # bge-m3 dimensionality
                max_token_size=8192,
                func=lambda texts: ollama_embed(
                    texts, 
                    embed_model="bge-m3", 
                    host="http://localhost:11434"
                ),
            ),
        )
    return rag

async def index_document(file_path: str):
    """Reads a file and inserts it into the LightRAG knowledge graph"""
    print(f"Indexing document: {file_path}")
    rag_instance = get_rag()
    try:
        await rag_instance.initialize_storages()
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
            await rag_instance.ainsert(content)
        print(f"Successfully indexed: {file_path}")
    except Exception as e:
        print(f"Error indexing {file_path}: {e}")

async def query_knowledge(question: str, mode: str = "hybrid") -> str:
    """Queries the Local Sentinel's knowledge graph using different modes (hybrid, local, global)."""
    print(f"Querying knowledge graph ({mode}) for: '{question}'")
    rag_instance = get_rag()
    await rag_instance.initialize_storages()
    result = await rag_instance.aquery(question, param=QueryParam(mode=mode))
    return result

async def explore_entity(entity_name: str) -> str:
    """
    Specifically queries the knowledge graph for a single entity to pull its detailed subgraph context.
    This facilitates the Agentic RAG multi-hop traversal.
    """
    print(f"Deep exploring entity: '{entity_name}'")
    rag_instance = get_rag()
    await rag_instance.initialize_storages()
    # Local mode focuses deeply on specific nodes rather than a semantic broad search
    result = await rag_instance.aquery(f"What are all the facts, relationships, and details regarding {entity_name}?", param=QueryParam(mode="local"))
    return result

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python knowledge_layer.py [index <file> | query <question>]")
        sys.exit(1)
        
    command = sys.argv[1]
    
    if command == "index":
        if len(sys.argv) < 3:
            print("Please provide a file to index: python knowledge_layer.py index <file>")
        else:
            asyncio.run(index_document(sys.argv[2]))
    elif command == "query":
        if len(sys.argv) < 3:
            print("Please provide a question: python knowledge_layer.py query <question>")
        else:
            question = " ".join(sys.argv[2:])
            print(asyncio.run(query_knowledge(question)))
    else:
        print(f"Unknown command: {command}")
