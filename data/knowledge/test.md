# The Local Sentinel Project
The Local Sentinel is a highly secure, private AI system designed by the user. It runs entirely on the Mac M4 locally, ensuring that no data is leaked out.
The architecture consists of:
1. Foundation: Llama 3.1 8B via Ollama.
2. Knowledge Layer: LightRAG for precise vector and graph relations.
3. Action Layer: FastMCP tooling to access the filesystem and OS safely.
4. Orchestrator: SmolAgents to connect the brain, memory, and actions.
5. Interface: Open WebUI tunneled securely through Tailscale.
