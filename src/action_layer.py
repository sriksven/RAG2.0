import os
import subprocess
import sqlite3
import urllib.request
import urllib.parse
import json
import re
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Local Sentinel Actions")

@mcp.tool()
def execute_opencode_command(command: str) -> str:
    """
    Executes a shell command safely on the macOS terminal.
    Provides the agent "hands" to manipulate the system or run build tools.
    
    Args:
        command: The shell command to run (e.g. 'ls -la', 'python script.py').
    """
    # Extremely basic safety check to prevent obvious catastrophic commands
    forbidden = ["rm -rf /", "mkfs", "> /dev/disk"]
    for blocked in forbidden:
        if blocked in command:
            return f"Error: Command '{command}' contains forbidden sequence '{blocked}'."
            
    print(f"Executing OpenCode: {command}")
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=60
        )
        output = f"Exit code: {result.returncode}\n"
        if result.stdout:
            output += f"STDOUT:\n{result.stdout}\n"
        if result.stderr:
            output += f"STDERR:\n{result.stderr}\n"
        return output
    except subprocess.TimeoutExpired:
        return "Error: Command timed out after 60 seconds."
    except Exception as e:
        return f"Execution error: {e}"

@mcp.tool()
def read_local_file(filepath: str) -> str:
    """
    Reads the full text content of a local file.
    
    Args:
        filepath: Absolute or relative path to the file.
    """
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        return f"Error reading file {filepath}: {e}"

@mcp.tool()
def web_search(query: str) -> str:
    """
    Searches the web as a fallback mechanism if information is missing from the local graph.
    Uses duckduckgo-lite HTML parsing to avoid API keys when possible.
    
    Args:
        query: Information to search for.
    """
    try:
        import ssl
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE

        # A simple non-API based web search using duckduckgo html
        url = "https://html.duckduckgo.com/html/?q=" + urllib.parse.quote(query)
        req = urllib.request.Request(
            url, 
            data=None, 
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        )
        response = urllib.request.urlopen(req, context=ctx)
        html = response.read().decode('utf-8')
        
        # Super naive parsing to extract snippets (for an API-free approach)
        # Real implementation would use Serper or Brave Search API keys if available.
        snippets = []
        parts = html.split('class="result__snippet')
        for part in parts[1:5]: # Top 4 results
            snippet = part.split('>', 1)[1].split('</a>', 1)[0]
            # Strip tags
            clean_snippet = re.sub('<[^<]+>', '', snippet).strip()
            snippets.append(clean_snippet)
            
        if snippets:
            return "Web Search Results:\n" + "\n---\n".join(snippets)
        return "No clear results found."
    except Exception as e:
        return f"Web search failed: {e}"

if __name__ == "__main__":
    # In a real environment, you run this as an MCP server with standard I/O streams
    # or expose it via SSE. FastMCP handles this when `mcp.run()` is called.
    mcp.run()
