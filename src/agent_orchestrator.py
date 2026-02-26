import asyncio
import sys

from smolagents import CodeAgent, OpenAIServerModel, tool

# Import our custom layers
from knowledge_layer import query_knowledge, explore_entity
from action_layer import execute_opencode_command, read_local_file, web_search

# Set up the LLM pointing to our local Llama 3.1:8b via Ollama's OpenAI-compatible endpoint
model = OpenAIServerModel(
    model_id="llama3.1:8b",
    api_base="http://localhost:11434/v1",
    api_key="ollama" # Fake key needed for the client
)

import threading

_shared_loop = asyncio.new_event_loop()
def _start_loop():
    asyncio.set_event_loop(_shared_loop)
    _shared_loop.run_forever()

_loop_thread = threading.Thread(target=_start_loop, daemon=True)
_loop_thread.start()

def __run_async(coro):
    future = asyncio.run_coroutine_threadsafe(coro, _shared_loop)
    return future.result()

# Convert knowledge layer into a tool
@tool
def query_knowledge_graph(question: str) -> str:
    """
    Queries The Local Sentinel's state-aware knowledge graph (GraphRAG).
    Use this to look up facts, relationships, and context about the user's data.
    
    Args:
        question: The question or search query to run against the graph.
    """
    return __run_async(query_knowledge(question, mode="hybrid"))

@tool
def deep_explore_entity_subgraph(entity_name: str) -> str:
    """
    For Agentic RAG: Use this only when you need deeper, specific facts about a single entity
    you discovered in a previous query. It performs a local graph-node extraction.
    
    Args:
        entity_name: The exact name of the concept, person, or object to explore.
    """
    return __run_async(explore_entity(entity_name))

@tool
def run_secure_terminal_command(command: str) -> str:
    """
    Executes a shell command safely on the macOS terminal.
    
    Args:
        command: The shell command to run (e.g. 'ls -la', 'python script.py').
    """
    return execute_opencode_command(command)

@tool
def read_file(filepath: str) -> str:
    """
    Reads the full text content of a local file.
    
    Args:
        filepath: Absolute or relative path to the file.
    """
    return read_local_file(filepath)

@tool
def fallback_web_search(query: str) -> str:
    """
    Searches the web as a fallback mechanism if information is missing locally.
    
    Args:
        query: Information to search for.
    """
    return web_search(query)

# Initialize the CodeAgent with all our tools
agent = CodeAgent(
    tools=[query_knowledge_graph, deep_explore_entity_subgraph, run_secure_terminal_command, read_file, fallback_web_search],
    model=model,
    max_steps=8, # Increased to allow deep multi-hop RAG
    name="local_sentinel",
    description="A fully private, action-oriented research agent utilizing Agentic RAG."
)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        prompt = " ".join(sys.argv[1:])
        print(f"Agent received prompt: {prompt}")
        print("-" * 50)
        result = agent.run(prompt)
        print("-" * 50)
        print("Final Result:")
        print(result)
    else:
        print("Usage: python agent_orchestrator.py [prompt]")
