# StudyBuddy — 1-Day Cursor Build Plan

> **Goal:** A production-architecture AI learning platform that showcases RAG, LangChain, LangGraph, LLM Evaluation, and LangSmith observability — built in one day using Cursor.
>
> **Portfolio signal:** Every module in this project maps directly to a skill Upwork clients search for. This isn't a demo — it's a reference implementation.

---

## Architecture Decisions (made upfront so you don't waste time deciding during the build)

| Decision | Choice | Why |
|----------|--------|-----|
| Backend framework | **FastAPI** | What AI clients search for; async-native for LLM calls |
| Vector DB | **Qdrant** (Docker, local) | Open-source, best docs, easy to self-host for demo |
| Embeddings | **OpenAI text-embedding-3-small** | Fast, cheap, 1536 dims, works great with Qdrant |
| Primary LLM | **GPT-4o-mini** | Cost-efficient for generation; use GPT-4o only for grading |
| Orchestration | **LangChain + LangGraph** | LangChain for chains/RAG; LangGraph for adaptive agent |
| Observability | **LangSmith** | 3 env vars, auto-traces everything — zero extra code |
| RAG evaluation | **Ragas** | Scores retrieval quality; shows LLM eval maturity |
| PDF parsing | **PyMuPDF (fitz)** | Fastest, most reliable for complex PDFs |
| Slides parsing | **python-pptx** | For PowerPoint slides |
| Frontend | **React + Vite + Tailwind CSS** | Fastest to build with Cursor |
| DB (metadata) | **PostgreSQL** (via SQLAlchemy + asyncpg) | You know it; stores users, sessions, scores |
| File storage | **Local /uploads** (mention S3 in README) | Avoids AWS setup overhead on build day |
| Deployment | **GitHub + README + Loom demo** | No hosting cost; clients care about the code |

---

## Project Structure

```
studybuddy/
├── backend/
│   ├── main.py                    # FastAPI app entry point
│   ├── config.py                  # Settings (pydantic-settings)
│   ├── database.py                # Async SQLAlchemy setup
│   ├── api/
│   │   └── routes/
│   │       ├── documents.py       # Upload + process endpoint
│   │       ├── assessments.py     # Generate + attempt + grade
│   │       ├── chat.py            # Topic chatbot
│   │       └── learning.py        # LangGraph adaptive session
│   ├── core/
│   │   ├── rag/
│   │   │   ├── ingestion.py       # PDF/PPTX parse → chunk → embed → store
│   │   │   ├── retrieval.py       # Qdrant similarity search + reranking
│   │   │   └── vector_store.py    # Qdrant client wrapper
│   │   ├── assessment/
│   │   │   ├── generator.py       # LLM structured output → MCQ/Short/Long
│   │   │   └── grader.py          # LLM-as-judge grading + feedback
│   │   ├── graph/
│   │   │   └── adaptive_agent.py  # LangGraph stateful learning agent
│   │   └── chat/
│   │       └── topic_bot.py       # RAG-powered conversational chain
│   ├── models/
│   │   ├── db.py                  # SQLAlchemy ORM models
│   │   └── schemas.py             # Pydantic request/response schemas
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── Upload.jsx         # Document upload + topic extraction
│   │   │   ├── Assess.jsx         # Take assessment, view score + feedback
│   │   │   ├── Chat.jsx           # Topic chatbot
│   │   │   └── Dashboard.jsx      # Progress, weak topics, scores
│   │   ├── components/
│   │   │   ├── DocumentCard.jsx
│   │   │   ├── QuestionCard.jsx   # Renders MCQ / short / long formats
│   │   │   ├── ScoreBar.jsx
│   │   │   └── ChatWindow.jsx
│   │   ├── api/                   # Axios API client
│   │   └── App.jsx
│   ├── package.json
│   └── vite.config.js
├── docker-compose.yml             # Qdrant + PostgreSQL + backend
├── .env.example
└── README.md
```

---

## Environment Variables (.env.example)

```bash
# LLM
OPENAI_API_KEY=sk-...

# LangSmith observability (free tier)
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=ls-...
LANGCHAIN_PROJECT=studybuddy

# Vector DB
QDRANT_HOST=localhost
QDRANT_PORT=6333
QDRANT_COLLECTION=studybuddy_docs

# Database
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/studybuddy

# App
MAX_UPLOAD_SIZE_MB=50
CHUNK_SIZE=800
CHUNK_OVERLAP=100
```

Setting `LANGCHAIN_TRACING_V2=true` is all you need — LangSmith auto-traces every LangChain call. Nothing else to configure.

---

## Hour-by-Hour Build Order

> Follow this order strictly. Each phase produces a working endpoint you can test before moving on. Don't skip ahead.

### Phase 0 — Project Bootstrap (30 min)

**What to do:**
1. Create the folder structure above
2. `docker-compose up -d` to start Qdrant + PostgreSQL
3. `pip install` all dependencies (list below)
4. Set up FastAPI app skeleton in `main.py` with health check endpoint
5. Set up LangSmith env vars

**Cursor prompt to use:**
```
Create a FastAPI application with the following structure: [paste structure above].
Include:
- Async SQLAlchemy setup with PostgreSQL
- Qdrant client initialization
- LangSmith environment configuration via pydantic-settings
- A /health GET endpoint that returns {"status": "ok", "qdrant": "connected"}
- CORS middleware configured for localhost:5173 (Vite dev server)
- All routers registered but with placeholder 200 responses for now
Use Python 3.11, FastAPI 0.111, pydantic-settings 2.x.
```

**Requirements.txt (complete list):**
```
fastapi==0.111.0
uvicorn[standard]==0.30.0
pydantic-settings==2.3.0
sqlalchemy[asyncio]==2.0.30
asyncpg==0.29.0
alembic==1.13.1
python-multipart==0.0.9

# LangChain stack
langchain==0.2.6
langchain-openai==0.1.14
langchain-community==0.2.6
langchain-qdrant==0.1.1
langgraph==0.1.14
langsmith==0.1.77

# Document parsing
pymupdf==1.24.5
python-pptx==0.6.23
python-docx==1.1.2

# Vector DB
qdrant-client==1.9.1

# Evaluation
ragas==0.1.14

# Utils
httpx==0.27.0
python-jose==3.3.0
passlib[bcrypt]==1.7.4
```

---

### Phase 1 — RAG Ingestion Pipeline (1.5 hours)

**What to build:** The pipeline that takes an uploaded PDF/PPTX, extracts text, chunks it, embeds it, and stores it in Qdrant.

**Cursor prompt for `core/rag/ingestion.py`:**
```
Build a document ingestion pipeline in Python using LangChain and Qdrant.

The pipeline should:
1. Accept a file path and document metadata (doc_id, course_name, chapter, user_id)
2. Parse PDFs using PyMuPDF (fitz) — extract text page by page, preserve page numbers in metadata
3. Parse PPTX using python-pptx — extract text per slide, preserve slide numbers in metadata
4. Chunk text using LangChain RecursiveCharacterTextSplitter with chunk_size=800, chunk_overlap=100
5. Embed chunks using OpenAI text-embedding-3-small
6. Store in Qdrant collection "studybuddy_docs" with payload: {doc_id, user_id, course, chapter, page_num, chunk_index}
7. Return: total_chunks stored, list of extracted topics (use GPT-4o-mini to extract 5-10 topic names from the content)
8. Wrap the entire pipeline with LangSmith tracing using @traceable decorator

Use async where possible. Qdrant client should be initialized once and passed in.
```

**Cursor prompt for `api/routes/documents.py`:**
```
Build a FastAPI router for document management:

POST /documents/upload
- Accept multipart form: file (PDF/PPTX/DOCX), course_name: str, chapter: str
- Validate file type and size (max 50MB)
- Save file to /uploads/{user_id}/{filename}
- Call the ingestion pipeline (async)
- Save document record to PostgreSQL (doc_id, filename, course, chapter, chunk_count, topics, status, created_at)
- Return: {doc_id, topics: [], chunk_count, status: "processed"}

GET /documents/
- Return all documents for the current user with their topics and status

DELETE /documents/{doc_id}
- Delete from Qdrant (filter by doc_id) and PostgreSQL
```

**Test after Phase 1:** Upload a PDF and confirm chunks appear in Qdrant. Check LangSmith dashboard — you should see your first traces.

---

### Phase 2 — Assessment Generator (1.5 hours)

**What to build:** Given a topic + doc_id, generate a structured assessment with MCQ, short, and long Q&A using the RAG context.

**The key design:** Use LangChain's structured output (`.with_structured_output()`) to force the LLM to return valid assessment JSON every time. No parsing hacks.

**Cursor prompt for `core/assessment/generator.py`:**
```
Build an assessment generator using LangChain structured output and RAG.

Pydantic models to define:
- MCQOption: {option_id: str, text: str}
- MCQQuestion: {question_id: str, question: str, options: List[MCQOption], correct_option_id: str, explanation: str}
- ShortQuestion: {question_id: str, question: str, expected_answer_points: List[str], max_score: int}
- LongQuestion: {question_id: str, question: str, rubric: List[str], max_score: int}
- Assessment: {assessment_id: str, topic: str, doc_id: str, difficulty: str, mcq: List[MCQQuestion], short: List[ShortQuestion], long: List[LongQuestion]}

Generator function: async generate_assessment(topic, doc_id, user_id, difficulty="medium", mcq_count=5, short_count=3, long_count=1)
1. Retrieve top-15 relevant chunks from Qdrant filtered by doc_id using the topic as query
2. Build context string from retrieved chunks
3. Call GPT-4o-mini with structured output targeting the Assessment model
4. Use this system prompt:
   "You are an expert educator. Generate a {difficulty} difficulty assessment on the topic '{topic}' using ONLY the provided course content. 
   For MCQs: create plausible distractors, never make the correct answer obvious. 
   For short questions: list the key points the answer must contain.
   For long questions: provide a detailed rubric.
   Base everything strictly on the provided content."
5. Persist assessment to PostgreSQL
6. Wrap with @traceable

Return the Assessment object.
```

**Cursor prompt for `api/routes/assessments.py`:**
```
Build assessment routes:

POST /assessments/generate
- Body: {doc_id, topic, difficulty: "easy"|"medium"|"hard", mcq_count, short_count, long_count}
- Call generator, return Assessment

GET /assessments/{assessment_id}
- Return assessment (without correct answers for MCQ — strip correct_option_id before returning)

POST /assessments/{assessment_id}/attempt
- Body: {answers: [{question_id, answer_text or selected_option_id}]}
- Call grader (Phase 3), return AttemptResult

GET /assessments/history
- Return all past attempts for the user with scores
```

---

### Phase 3 — AI Grading Pipeline (1 hour)

**What to build:** Grade student responses. MCQ is deterministic. Short and long answers use LLM-as-judge with the rubric from the assessment.

**Cursor prompt for `core/assessment/grader.py`:**
```
Build an LLM-as-judge grading pipeline.

Pydantic models:
- QuestionScore: {question_id: str, score: float, max_score: float, feedback: str, correct_answer: str}
- AttemptResult: {attempt_id: str, assessment_id: str, total_score: float, max_score: float, percentage: float, grade: str, question_scores: List[QuestionScore], overall_feedback: str, weak_areas: List[str]}

Grading logic:
1. MCQ: compare selected_option_id to correct_option_id. Score = 1 or 0. Feedback = explanation from question.
2. Short answer: Use GPT-4o (not mini — quality matters here) with structured output.
   Prompt: "You are a strict but fair academic grader. The student answered: '{answer}'. 
   The expected key points are: {expected_points}. 
   Score out of {max_score}. Deduct points for missing key points, award partial credit.
   Return: score (float), feedback (specific, cite what was missing), correct_answer (model answer)."
3. Long answer: Same but use the rubric. Check each rubric criterion. Provide criterion-by-criterion feedback.
4. Compute total_score, percentage, assign grade (A/B/C/D/F).
5. Extract weak_areas: topics/concepts the student clearly didn't understand based on feedback patterns.
6. Wrap entire grader with @traceable.
7. Save AttemptResult to PostgreSQL including weak_areas list.
```

**Test after Phase 3:** Generate an assessment, submit some wrong answers, and verify: scores are correct, feedback is specific, LangSmith shows the grading traces.

---

### Phase 4 — Topic Chatbot (30 min)

**What to build:** RAG-powered chatbot that answers questions about a specific topic using the uploaded documents as the knowledge base. Keep conversation history.

**Cursor prompt for `core/chat/topic_bot.py`:**
```
Build a RAG-powered conversational chain using LangChain.

Function: async chat(message: str, doc_id: str, topic: str, conversation_history: List[dict], user_id: str)

Implementation:
1. Use LangChain ConversationalRetrievalChain
2. Retriever: Qdrant with filter {doc_id: doc_id}, top_k=8
3. LLM: GPT-4o-mini with temperature=0.3
4. System prompt: "You are StudyBuddy, a helpful and patient academic tutor. 
   Answer questions about '{topic}' using ONLY the provided course material.
   If the answer isn't in the material, say so — never make things up.
   Explain at the level of a university student. Be concise but complete.
   When relevant, cite the page/slide number from the source material."
5. Maintain conversation_history as LangChain message objects (HumanMessage, AIMessage)
6. Return: {response: str, sources: [{page_num, chunk_preview}]}
7. Wrap with @traceable
```

**API route — add to `chat.py`:**
```
POST /chat/message
- Body: {doc_id, topic, message, session_id}
- Load conversation history from session (store in PostgreSQL or Redis-compatible dict for demo)
- Call topic_bot.chat()
- Save message + response to chat history
- Return {response, sources, session_id}

GET /chat/history/{session_id}
- Return full conversation history
```

---

### Phase 5 — LangGraph Adaptive Learning Agent (2 hours)

**This is the most impressive module.** A stateful agent that tracks the student's performance across topics, identifies weak areas, and automatically routes them to targeted practice — all orchestrated by LangGraph.

**The graph design:**

```
[START]
   |
   v
[select_topic]  ← picks weakest topic based on student profile
   |
   v
[generate_assessment]  ← RAG assessment for selected topic
   |
   v
[await_student_answers]  ← human-in-the-loop node (LangGraph interrupt)
   |
   v
[grade_responses]  ← LLM-as-judge grading
   |
   v
[update_profile]  ← update topic scores in state
   |
   v
[should_continue?]  ← conditional edge
   |              |
   v              v
[select_topic]  [END]  ← ends if session_limit reached or all topics mastered
```

**Cursor prompt for `core/graph/adaptive_agent.py`:**
```
Build a LangGraph stateful learning agent for adaptive study sessions.

State definition (TypedDict):
- user_id: str
- doc_id: str
- topic_scores: Dict[str, float]  # topic → score percentage (0-100)
- available_topics: List[str]  # all topics from the document
- session_attempts: int
- max_attempts: int  # configurable, default 5
- current_assessment: Optional[dict]  # current assessment in progress
- current_attempt_result: Optional[dict]  # last graded result
- session_history: List[dict]  # log of topics attempted + scores
- is_complete: bool

Nodes to implement:
1. select_topic(state): 
   - Find topic with lowest score in topic_scores
   - If all topics > 80%, mark is_complete=True
   - Return updated state with selected topic

2. generate_assessment(state):
   - Call assessment generator for the selected topic
   - Store in state.current_assessment
   - Return state

3. grade_responses(state):
   - Called after student submits answers (passed via state update)
   - Call grader with current_assessment + student answers
   - Update topic_scores[current_topic] with new score
   - Append to session_history
   - Increment session_attempts
   - Return state

4. update_profile(state):
   - Persist updated topic_scores to PostgreSQL
   - Return state

5. should_continue(state) → Literal["select_topic", "end"]:
   - If session_attempts >= max_attempts: return "end"
   - If is_complete: return "end"
   - Else: return "select_topic"

Graph compilation:
- Use StateGraph(StudySessionState)
- Add all nodes
- Add conditional edge from update_profile using should_continue
- Compile with MemorySaver checkpointer (enables session persistence)

Key: Use interrupt_before=["grade_responses"] so the graph pauses waiting for student answers. This is the human-in-the-loop pattern.

API integration:
- POST /learning/session/start → creates graph instance, returns session_id + first assessment
- POST /learning/session/{session_id}/submit → resumes graph with student answers, returns next assessment or completion summary
- GET /learning/session/{session_id}/profile → returns current topic_scores
```

**Test after Phase 5:** Start a session, submit wrong answers, confirm the agent keeps routing you back to the weak topic. Start a new session with all correct answers, confirm it progresses through topics. Check LangSmith — you should see the full graph execution trace.

---

### Phase 6 — React Frontend (2 hours)

Build with Cursor. Give it the full API contract and let it scaffold everything.

**Overall Cursor prompt for frontend:**
```
Build a React + Vite + Tailwind CSS frontend for a study app called StudyBuddy.

Pages:
1. Upload page (/upload)
   - Drag-and-drop file upload (PDF, PPTX, DOCX)
   - Fields: course name, chapter name
   - After upload: show extracted topics as chips
   - Show processing status with spinner

2. Assess page (/assess)
   - Left sidebar: list of uploaded documents + their topics
   - Click a topic → generates an assessment
   - Assessment view:
     - MCQ: radio buttons for options
     - Short: textarea input
     - Long: larger textarea with word count
   - Submit button → shows results with per-question feedback
   - Score displayed as percentage with color (green >70, yellow 40-70, red <40)

3. Chat page (/chat)
   - Select document + topic from dropdown
   - Chat window with message bubbles
   - Sources panel on the right showing cited pages
   - Typing indicator while waiting for response

4. Dashboard page (/dashboard) — main page
   - Topic mastery radar chart (use Recharts)
   - Recent assessments table with scores
   - Weak topics highlighted in red
   - "Start adaptive session" button → opens adaptive learning mode
   - Adaptive session: shows current assessment, submits answers, shows next topic automatically

Navigation: top navbar with StudyBuddy logo + page links.
Color scheme: deep navy (#0F172A) + electric blue (#3B82F6) + white. Clean, modern.
API base URL: http://localhost:8000. Use axios for all requests.
```

---

### Phase 7 — README + Demo Polish (30 min)

Your README is part of your portfolio. Clients read it.

**README structure:**

```markdown
# StudyBuddy — AI-Powered Learning Platform

> Production-grade RAG system with LangGraph adaptive agent, LLM evaluation, 
> and LangSmith observability. Built for university students, architected for enterprise.

## Architecture

[Paste a simple ASCII or Mermaid diagram of the pipeline]

## What this demonstrates

- **RAG Pipeline** — Document ingestion → Qdrant vector store → semantic retrieval
- **LLM Evaluation** — LLM-as-judge grading with rubric-based scoring (Ragas metrics)
- **LangGraph Agent** — Stateful adaptive learning loop with human-in-the-loop interrupts
- **LangSmith Observability** — Every chain, retrieval, and grading call traced end-to-end
- **Structured LLM Output** — Pydantic-validated assessment generation (no parsing hacks)

## Tech Stack

**AI:** LangChain · LangGraph · GPT-4o · text-embedding-3-small · LangSmith · Ragas  
**Vector DB:** Qdrant (Pinecone-compatible retriever interface included)  
**Backend:** FastAPI · PostgreSQL · SQLAlchemy async · Docker  
**Frontend:** React · Vite · Tailwind CSS · Recharts

## Quick Start

[docker-compose instructions]
[env setup]
[run instructions]

## LangSmith Traces

[Screenshot of a real LangSmith trace showing the adaptive agent graph execution]
```

---

## Common Cursor Tips for This Build

**When Cursor gets confused about async SQLAlchemy:**
```
Use async_sessionmaker and AsyncSession throughout. Never use Session directly. 
All database operations must be in an async context manager: async with async_session() as session:
```

**When LangGraph state doesn't persist between API calls:**
```
Compile the graph with MemorySaver: graph = workflow.compile(checkpointer=MemorySaver())
Use thread_id (= session_id) in config: config = {"configurable": {"thread_id": session_id}}
Pass config to every graph.ainvoke() and graph.astream() call.
```

**When Qdrant filtering doesn't work:**
```
Use qdrant_client.models.Filter with FieldCondition and MatchValue.
Filter by payload field "doc_id". Example:
filter=Filter(must=[FieldCondition(key="doc_id", match=MatchValue(value=doc_id))])
```

**When structured output hallucinations break JSON parsing:**
```
Use model.with_structured_output(YourPydanticModel, method="json_mode") 
and add "Respond with valid JSON only." to the system prompt.
```

---

## What Each Module Proves to Clients

| Module | Upwork skill it demonstrates |
|--------|------------------------------|
| RAG ingestion pipeline | LangChain, Vector DBs (Qdrant), Embeddings |
| Assessment generator | Structured LLM output, Prompt engineering |
| Grading pipeline | LLM Evaluation, LLM-as-judge pattern |
| Topic chatbot | RAG, Conversational AI, Source attribution |
| LangGraph adaptive agent | LangGraph, Agentic workflows, Stateful agents, HITL |
| LangSmith traces | Observability, Production LLM systems |
| FastAPI backend | FastAPI, Async Python, REST API design |
| PostgreSQL + Qdrant | Hybrid data architecture |
| React frontend | Full-stack AI application delivery |

---

## After the Build — Portfolio Framing

**Upwork portfolio title:**
> "AI-Powered Learning Platform — RAG Pipeline, LangGraph Adaptive Agent, LLM-as-Judge Evaluation"

**Upwork portfolio description:**
> End-to-end AI learning platform built with production architecture. Students upload course material (PDF/PPTX), the system ingests and indexes it via a LangChain + Qdrant RAG pipeline, then generates structured assessments (MCQ, short, long Q&A) using GPT-4o with strict Pydantic output validation. Student responses are graded by an LLM-as-judge pipeline with rubric-based scoring. A LangGraph stateful agent tracks topic mastery across the session and adaptively routes students to their weakest areas. Every LLM call is traced end-to-end in LangSmith. FastAPI backend, React frontend, PostgreSQL + Qdrant storage.

**Stack tags to select:** Python, FastAPI, LangChain, LangGraph, OpenAI API, Qdrant, RAG, LLM Integration, React

---

## Ragas Evaluation (Bonus — add at end if time allows)

Add a `/eval/rag` endpoint that runs Ragas metrics on your retrieval pipeline:

```python
from ragas import evaluate
from ragas.metrics import faithfulness, answer_relevancy, context_precision

# Run after generating a few assessments to get sample Q/A/context triples
results = evaluate(dataset, metrics=[faithfulness, answer_relevancy, context_precision])
```

Include the Ragas scores (faithfulness, answer relevancy, context precision) in your README. Showing "faithfulness: 0.94" is concrete proof your RAG pipeline is production-quality, not just a demo.
