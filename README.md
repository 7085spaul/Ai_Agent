# Sales Assistant Agent

A persistent AI sales assistant API with cross-session memory, tool use, and self-evaluation.

## Live Demo

**Render URL:** https://ai-agent-2-ksna.onrender.com

*Note: Deployed to Render instead of Railway due to Railway trial expiration.*

## Architecture

```
┌─────────────┐
│   Client    │
└──────┬──────┘
       │ HTTP Request
       ▼
┌─────────────┐
│ FastAPI     │
│   Routes    │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ ChatService │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ SalesAgent  │
│ (LLM Loop)  │
└──────┬──────┘
       │
       ├──────────────┬──────────────┐
       ▼              ▼              ▼
┌──────────┐  ┌──────────┐  ┌──────────┐
│ Catalog  │  │ Memory   │  │ Evaluator│
│  Tools   │  │  Tools   │  │          │
└────┬─────┘  └────┬─────┘  └────┬─────┘
     │             │             │
     ▼             ▼             │
┌──────────┐  ┌──────────┐       │
│ Catalog  │  │ SQLite   │       │
│  JSON    │  │  Memory  │       │
└──────────┘  └──────────┘       │
                                   │
                                   ▼
                            ┌──────────┐
                            │ OpenAI   │
                            │   API    │
                            └──────────┘
```

## Memory Design Decision

**Current Implementation:** SQLite with explicit key-value storage

I chose SQLite for this implementation because:
- **Zero configuration:** No external database setup required
- **File-based persistence:** Easy to deploy and debug
- **Sufficient for demo:** Handles the required use case well

The memory is stored in two tables:
1. `messages` - Full conversation history with eval scores
2. `memory` - Key-value facts extracted from conversations

**At Scale:** I would switch to PostgreSQL because:
- **Better concurrency:** Handles multiple simultaneous users
- **Vector similarity:** Could add pgvector for semantic memory search
- **Horizontal scaling:** Can be replicated across instances
- **Advanced features:** Better indexing, JSONB support, full-text search

The abstraction layer (`MemoryBackend`) makes this swap trivial - only one file needs to change.

## Eval Design

**Implementation:** LLM self-scoring using GPT-4o-mini

The evaluator prompts the LLM to score its own response on three dimensions:
- **Groundedness:** Is the response factually accurate based on context?
- **Relevance:** Does it directly address the user's question?
- **Confidence:** Overall confidence in the response quality

**Limitations:**
- **Subjective:** The LLM is grading itself, which can be biased
- **Context-dependent:** Scores may vary based on prompt wording
- **No ground truth:** No objective benchmark to validate against

**Production Replacement:** At scale, I would use:
- **Separate eval model:** Use a different model (e.g., GPT-4) to evaluate responses
- **Human feedback:** Incorporate human ratings to fine-tune the evaluator
- **Automated tests:** Unit tests with known good/bad responses
- **Monitoring:** Track flagged responses and review patterns

## API Endpoints

### POST /api/chat/{user_id}
Send a message and get a response with self-evaluation.

**Request:**
```json
{
  "message": "What's your enterprise pricing?",
  "session_id": "optional-uuid"
}
```

**Response:**
```json
{
  "response": "Our Enterprise plan is $499/month and includes unlimited users, SSO, audit logs, and SLA.",
  "eval": {
    "groundedness": 0.95,
    "relevance": 0.92,
    "confidence": 0.90,
    "flagged": false,
    "reasoning": "Response sourced directly from catalog. User context applied."
  },
  "tools_called": ["search_catalog"],
  "session_id": "uuid"
}
```

### GET /api/chat/{user_id}/history
Get full conversation history across all sessions.

### DELETE /api/chat/{user_id}/memory
Wipe a user's memory (GDPR-style reset).

### GET /api/catalog
Returns the product/pricing catalog.

### GET /api/health
Service health check.

## Cross-Session Memory Demo

These two curl commands demonstrate memory persisting across separate API calls:

**Call 1: Set context about pricing**
```bash
curl -X POST https://ai-agent-2-ksna.onrender.com/api/chat/user123 \
  -H "Content-Type: application/json" \
  -d '{"message": "What is your enterprise pricing?"}'
```

**Call 2: Reference previous context**
```bash
curl -X POST https://ai-agent-2-ksna.onrender.com/api/chat/user123 \
  -H "Content-Type: application/json" \
  -d '{"message": "Does that include SSO?"}'
```

The second call will understand "that" refers to the Enterprise plan mentioned in the first call, demonstrating cross-session memory.

## Setup

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and add your OpenAI API key
4. Run: `python main.py`

## Project Structure

```
app/
├── api/           # Route handlers only
│   └── chat.py    # All API endpoints
├── agents/        # Agent loop, tool definitions, eval logic
│   ├── agent.py   # Main agent with tool calling
│   └── evaluator.py # Self-evaluation logic
├── memory/        # Memory read/write layer (abstracted)
│   ├── base.py    # Abstract base class
│   └── sqlite_backend.py # SQLite implementation
├── models/        # Pydantic schemas
│   └── schemas.py # Request/response models
├── services/      # Chat service, eval service
│   └── chat_service.py # Business logic layer
└── tools/         # search_catalog, get_user_memory, flag_for_human
    ├── catalog_tools.py
    └── memory_tools.py
db/
├── models.py      # SQLAlchemy models
└── database.py    # Database connection
main.py            # Application entry point
catalog.json       # Mock product catalog
```

## Tradeoffs

1. **SQLite vs PostgreSQL:** Chose SQLite for simplicity, but PostgreSQL would be better for production scale
2. **LLM self-eval:** Simple to implement but subjective; separate eval model would be more robust
3. **Simple memory storage:** Key-value is easy but could benefit from semantic search at scale
4. **No rate limiting:** Added for demo simplicity; would add in production
5. **No authentication:** Demo-only; would add JWT/OAuth in production

## Bonus Features Implemented

- ✅ Flagged responses are stored in memory for human review
- ✅ Full conversation history with eval scores
- ✅ Session tracking across requests
