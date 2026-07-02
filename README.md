# Enterprise AI Customer Support Agent

An enterprise-grade, monorepo platform that allows organizations to upload documents and answer customer questions using Retrieval-Augmented Generation (RAG).

## Architecture
- **Frontend**: Next.js App Router, Tailwind CSS, shadcn/ui
- **Backend**: FastAPI (Python 3.12), SQLAlchemy, Celery
- **Database**: PostgreSQL
- **Cache/Broker**: Redis
- **AI Stack**: LangChain, FAISS, Hugging Face Embeddings, OpenAI (or Local Ollama) models
- **Deployment**: Docker Compose, Nginx, GitHub Actions CI

## Features
- JWT Role-Based Access Control (Admin, Agent, Customer)
- Async Document Processing (PDF, DOCX, TXT, CSV) via Celery
- Local FAISS Vector Embeddings
- Streaming Chat Interface with citations and markdown support
- Intent Classification & Conversation Summarization
- Admin Analytics Dashboard

## Getting Started

### Prerequisites
- Docker and Docker Compose
- (Optional) OpenAI API Key for GPT-3.5/4

### Local Deployment
1. Clone the repository.
2. In the root directory, create a `.env` file if you wish to override defaults:
   ```env
   OPENAI_API_KEY=your-key-here
   ```
3. Boot the platform using Docker Compose:
   ```bash
   docker-compose up --build -d
   ```
4. **Access the application**:
   - Web App: `http://localhost` (proxied via Nginx to frontend)
   - API Docs: `http://localhost:8000/docs`
   - Frontend Direct: `http://localhost:3000`

### Development
- **Backend**: Uses FastAPI with SQLAlchemy. Start the worker via `celery -A celery_worker.celery_app worker` if not using Docker.
- **Frontend**: Uses Next.js. Run `npm run dev` in the `/frontend` directory.

## Testing
- Backend unit/integration tests can be run via `pytest`.
- Frontend tests run via `jest`.
- GitHub Actions CI is configured to run tests automatically on `main`.
