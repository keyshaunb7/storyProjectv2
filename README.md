# Combined Story Project

FastAPI serves the frontend and stores stories and contributions in PostgreSQL. The generation endpoint calls the narrative director directly in Python, using the PlotAgent and Ollama (qwen3:4b). No separate orchestrator HTTP service is required.

## Run on Windows with Docker Desktop

1. Install and start Ollama on your computer.
2. Run `ollama pull qwen3:4b` in a terminal.
3. Ensure Ollama is running and accessible from Docker. The default Compose configuration uses `http://host.docker.internal:11434`. If needed, configure Ollama's listening address and restart Ollama; restrict access to trusted local clients.
4. In this project folder run `docker compose up --build`.
5. Open http://localhost:8000, create a story and enter a prompt.

Only the web application is published by Compose. PostgreSQL uses the internal Docker network. Ollama runs on the host; override OLLAMA_HOST in your environment if needed.

The existing CharacterAgent and DialogueAgent are placeholders, and narrative director validation/refinement methods remain unimplemented. Only PlotAgent is enabled. Generated contributions use the existing optimistic version check; concurrent changes return HTTP 409 instead of overwriting a story.

Stop with `docker compose down` (database volume is retained).
