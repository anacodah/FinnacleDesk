# FinnacleDesk System Architecture

## Table of Contents

- [Architecture Overview](#architecture-overview)
- [System Components](#system-components)
- [Architectural Layers](#architectural-layers)
- [Communication Mechanisms](#communication-mechanisms)
- [Data Flows](#data-flows)
- [Design Decisions](#design-decisions)
- [Module Breakdown](#module-breakdown)

---

## Architecture Overview

FinnacleDesk implements a **three-tier architecture** with **agentic AI orchestration** and **Model Context Protocol (MCP)** for tool integration.

**Core Architectural Pattern:**

```
Client Layer (Browser)
    ↓ HTTP/JSON
API Layer (FastAPI)
    ↓ Message Routing
AI Agent Layer (LangGraph + MCP)
    ↓ Function Calling
Business Logic Layer (Python)
    ↓ Transactions
Data Layer (SQLite + ChromaDB)
```

**Key Principles:**

1. **Privacy First:** Guards execute before AI to prevent cross-employee data exposure
2. **Deterministic Decisions:** Critical approvals use code-based rules, not AI generation
3. **Layered Defense:** Multiple checks (guard → AI → code rules → guardrails) before auto-approval
4. **Observable Execution:** Every step recorded for audit and debugging
5. **Cost-Effective Testing:** Replay mode enables zero-cost CI/CD with deterministic outputs

---

## System Components

### 1. **Frontend (Client Layer)**

**Technology:** Pre-built React SPA (static bundle)

**Responsibilities:**
- Render chat interface with message history
- Handle file uploads (receipt photos)
- Display structured responses (citations, confidence, choices)
- Show "What I did" execution steps

**Communication:** REST API over HTTP

**Entry Point:** `ui/index.html` (served by FastAPI)

---

### 2. **API Server (FastAPI)**

**Entry Point:** `main.py`

**Key Routes:**
- `GET /` → Serve React SPA
- `GET /api/employees` → Employee dropdown data
- `POST /api/chat` → Main message endpoint
- `GET /approve?t=<token>` → Manager approval page
- `POST /approve/confirm` → Record manager decision

**Responsibilities:**
- HTTP request handling
- Route employee data lookup
- Delegate to `handler.py` for message processing
- Serve static assets (`ui/assets/`)
- Manager approval UI rendering

**Configuration:**
- Binds to `127.0.0.1:8000` (never `localhost`)
- Single worker (MCP subprocess lifecycle)

---

### 3. **Message Handler**

**Module:** `handler.py`

**Responsibilities:**
- Validate employee ID against staff list
- Pre-AI refusal check (`guard.py`)
- Dispatch to receipt flow for image uploads
- Dispatch to waiting claim handler for confirmations
- Orchestrate AI agent via MCP runtime
- Add handbook citations and confidence scoring
- Append receipt reminder if claim is waiting

**Flow:**
```
Incoming message
    → Check employee exists
    → If image: Receipt flow
    → Run guard.refusal_for()
    → If refused: Return refusal
    → If waiting claim: Handle confirmation/correction
    → Otherwise: Run agent via MCP
    → Add citations from tool results
    → Return response
```

---

### 4. **Privacy Guard**

**Module:** `guard.py`

**Responsibilities:**
- Scan message text for employee IDs using regex (`\b[Ee]\d{3,4}\b`)
- Refuse if any ID other than asker's is found
- Execute **before** any AI call to prevent data exposure
- Return refusal title and reason for UI display

**Examples:**
- ✅ Allowed: "Show me my claims" (no other IDs)
- ✅ Allowed: "What is E012's meal limit?" when asked by E012
- ❌ Blocked: "Show me E012's claims" when asked by E017

---

### 5. **AI Agent (LangGraph)**

**Module:** `agent.py`

**Architecture:** State machine with model → tools → model loop

**State:**
```python
{
    "messages": List[Content],      # Gemini conversation history
    "steps": List[dict],            # Execution trace
    "tool_results": List[dict],     # Tool return values
    "tool_calls": List[FunctionCall],  # Pending tool requests
    "ai_calls": int,                # Count of model invocations
    "input_tokens": int,
    "output_tokens": int,
    "total_tokens": int,
    "reply": str                    # Final answer
}
```

**Graph Structure:**
```
START
  ↓
model_step (call Gemini)
  ↓
route (conditional edge)
  ├─→ tools_step (if tool_calls and ai_calls < 4)
  │     ↓
  │   (back to model_step)
  │
  └─→ END (if no tool_calls or limit reached)
```

**Configuration:**
- Max 4 AI calls per message (prevents infinite loops)
- System instruction provided by `model_tools.py`
- Tools discovered from MCP server at runtime

---

### 6. **MCP Server (Tool Layer)**

**Module:** `finnacle_mcp_server/server.py`

**Protocol:** Model Context Protocol (stdio transport)

**Lifecycle:**
- Started as subprocess by `mcp_runtime.py`
- Communication via stdin/stdout JSON-RPC
- Crashed server brings down parent process

**Available Tools:**

#### `search_handbook(question: str) → JSON`
Search finance policy handbook using semantic similarity.

**Returns:** Top 5 passages with rule_id, title, text, source, score

**Implementation:** `handbook_search.py`
- Query embedding via Gemini
- ChromaDB cosine similarity search
- Results sorted by score descending

#### `get_my_expense_claims() → JSON`
Get claims for the requesting employee.

**Input:** Empty object (no parameters)
- Employee ID supplied by desk via MCP `_meta.asker_id`
- Model has no way to request another employee's data

**Returns:** Claims with claim_id, expense_date, vendor, amount, status, status_words

**Implementation:**
- Query `claims` table WHERE `employee_id = asker_id`
- Sorted by expense_date DESC
- Includes human-readable status_words via `approvals.status_words()`

---

### 7. **Receipt Processing**

**Module:** `receipt_flow.py`

**Workflow:**

```
Photo upload
  ↓
Validate image type (PNG/JPEG/WebP)
  ↓
receipt_reader.read_receipt() [Gemini Vision]
  ↓
Extract: vendor, date, amount, category, printed_text, instructions_found
  ↓
Save to waiting_claims table
  ↓
Return confirmation prompt with choices ["Yes, file it", "Cancel"]

---

Employee confirms
  ↓
claim_decision.decide()
  ↓
Check 3 rules + AUTO-001 guardrails
  ↓
Save claim + checks to database
  ↓
If manager_review: Create approval links
  ↓
Return result with checks and citations
```

**Receipt Reader (`receipt_reader.py`):**
- Gemini Vision API (`gemini-2.0-flash-exp` multimodal model)
- Structured extraction using JSON schema
- Retry logic: 3 attempts for transient failures
- Detects suspicious instruction-like text

**Corrections:**
- Plain English: "total 1240", "date 2026-12-07", "vendor Cafe Aroma"
- Regex parsing in `_parse_corrections()`
- Updates waiting claim in-place

---

### 8. **Claim Decision Engine**

**Module:** `claim_decision.py` (orchestrator) + `claim_rules.py` (rules)

**Decision Process:**

```
claim_rules.decide_claim(claim, rules, earlier_claims, today)
  ↓
Check FIN-001: amount <= meal_limit[grade]?
Check FIN-003: age <= 30 days?
Check FIN-008: (vendor, date) in earlier claims?
  ↓
Return {decision, decided_by, checks}

claim_decision.decide() adds AUTO-001 guardrails:
  ↓
Check: category == "meal"?
Check: amount <= ₹2000?
Check: printed_text has no order phrases?
  ↓
If all pass: approved by AUTO-001
If FIN-003 or FIN-008 failed: refused
Otherwise: manager_review
```

**Rule Card (`data/rule_card.csv`):**
- Parameterized rules (meal limits by grade, deadlines)
- Reloaded on every decision (live configuration)
- Supports runtime changes without code deployment

**Guardrails:**
- Meal category check
- Amount threshold (₹2000 for automatic approval)
- Prompt injection detection (order_lines() regex patterns)

---

### 9. **Manager Approval System**

**Modules:** `approvals.py` (logic), `links.py` (crypto), `approval_pages.py` (UI)

**Link Generation:**
```
request_approval(claim)
  ↓
Generate expiry timestamp (48 hours from now)
  ↓
Create token: claim_id.decision.expiry.signature
  ↓
Signature = HMAC-SHA256(payload, secret_key)
  ↓
Return approve_link and reject_link
```

**Link Validation:**
```
check_token(token)
  ↓
Regex match: EXP-\d+\.(approve|reject)\.\d{10}\.([0-9a-f]{64})
  ↓
Recompute signature, compare with hmac.compare_digest()
  ↓
Check now >= expiry?
  ↓
Check expiry matches stored value in database?
  ↓
Return (outcome, claim_id, decision)
```

**Decision Recording (First-Click-Wins):**
```python
# Inside transaction
UPDATE claims
SET status = ?, decided_by = 'manager'
WHERE claim_id = ? AND status = 'manager_review'

# rowcount == 1: This click was first
# rowcount == 0: Already decided, nothing changed
```

**Secret Key:**
- 256-bit random key (32 bytes)
- Generated on first use
- Stored in `data/approval.key` with 0600 permissions
- Never leaves `approvals.py` module

---

### 10. **Data Layer**

#### **SQLite Database** (`data/claims.db`)

**Tables:**
1. `claims` — All expense claims
2. `claim_checks` — Audit trail of rule evaluations
3. `approval_requests` — Manager approval link metadata
4. `waiting_claims` — Receipts awaiting employee confirmation

**Transaction Patterns:**
- **Atomic claim creation:** Claim + checks + waiting claim deletion in one transaction
- **First-click-wins:** Guarded UPDATE with status check
- **Foreign keys enforced:** `PRAGMA foreign_keys = ON`

#### **ChromaDB Vector Store** (`chroma_data/`)

**Collection:** `finance_handbook`
- 13 rules from finance policy
- 768-dimensional embeddings (Gemini Embeddings)
- Cosine distance metric
- Metadata: rule_id, title, text, source

**Query Pattern:**
```python
# Embed question
embedding = model_mode.embed("query", "gemini-embedding-2", question, ...)

# Search
results = collection.query(query_embeddings=[embedding], n_results=5)

# Convert distance to similarity
score = 1.0 - distance
```

#### **CSV Reference Data**

- `employees.csv` — Staff list (employee_id, name, grade, department, ...)
- `rule_card.csv` — Rule parameters (grade limits, deadlines)
- `expense_claims.csv` — Seed data for database initialization

---

## Architectural Layers

### Layer 1: Presentation (Frontend)

**Component:** React SPA (pre-built static bundle)

**Responsibilities:**
- User interaction
- Display formatting
- File upload handling

**Technology:** React, bundled as ES modules + CSS

---

### Layer 2: API Gateway (FastAPI)

**Components:**
- `main.py` — HTTP server
- `approval_pages.py` — Manager UI routes

**Responsibilities:**
- Request routing
- Employee data lookup
- Static asset serving
- Error handling (always returns 200 with error in body)

---

### Layer 3: Business Logic & Orchestration

**Components:**
- `handler.py` — Message routing
- `guard.py` — Privacy enforcement
- `receipt_flow.py` — Receipt workflow
- `agent.py` — AI orchestration
- `claim_decision.py` — Decision coordination

**Responsibilities:**
- Workflow control
- Multi-step processes
- State management
- Tool coordination

---

### Layer 4: AI & Tool Execution

**Components:**
- **AI Agent:** `agent.py` (LangGraph)
- **Model Interface:** `model_tools.py`, `model_mode.py`
- **MCP Server:** `finnacle_mcp_server/server.py`
- **Tools:**
  - `handbook_search.py` — RAG search
  - `claims_store.py` → `get_my_expense_claims`

**Responsibilities:**
- LLM calls (Gemini)
- Tool discovery and execution
- Semantic search
- Embedding generation

---

### Layer 5: Domain Logic

**Components:**
- `claim_rules.py` — Three business rules
- `links.py` — Cryptographic operations
- `receipt_reader.py` — OCR logic

**Responsibilities:**
- Pure business logic
- No side effects
- Deterministic computations
- Testable in isolation

---

### Layer 6: Data Access

**Components:**
- `claims_store.py` — SQLite operations
- `handbook_search.py` — ChromaDB queries
- CSV readers embedded in modules

**Responsibilities:**
- Database transactions
- Query execution
- Data serialization
- Schema management

---

## Communication Mechanisms

### 1. **HTTP/JSON (Browser ↔ FastAPI)**

**Protocol:** RESTful HTTP with JSON payloads

**Request Example:**
```json
POST /api/chat
{
  "message": "What is my meal limit?",
  "employee_id": "E012",
  "history": [],
  "image": null,
  "image_mime": null
}
```

**Response Example:**
```json
{
  "reply": "The meal limit for Grade 3 is ₹2,500...",
  "steps": [...],
  "usage": {...},
  "citations": [...]
}
```

---

### 2. **Function Calls (FastAPI ↔ Handler ↔ Agent)**

**Pattern:** Synchronous Python function calls

**Example:**
```python
# main.py → handler.py
response = handler.handle(message_dict, asker_dict)

# handler.py → agent.py (via mcp_runtime)
result = run_with_mcp(lambda session: agent.answer(session, text, asker_id))
```

---

### 3. **MCP Protocol (Agent ↔ MCP Server)**

**Transport:** stdio (JSON-RPC over stdin/stdout)

**Lifecycle:**
```python
# mcp_runtime.py starts server
server = await server_params.create_session()

# Agent lists tools
tools = await server.list_tools()

# Agent calls tool
result = await server.call_tool(tool_name, arguments)
```

**Message Format:**
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "search_handbook",
    "arguments": {"question": "What is the meal limit?"},
    "_meta": {"asker_id": "E012"}
  }
}
```

---

### 4. **Gemini API Calls (Via model_mode.py)**

**Wrapper Functions:**
- `generate()` — Synchronous generation
- `generate_async()` — Async generation
- `embed()` — Embedding generation

**Mode Switching:**
```python
if MODEL_MODE == "replay":
    return load_recording(key)
elif MODEL_MODE == "record":
    response = call_gemini()
    save_recording(key, response)
    return response
else:  # live
    return call_gemini()
```

**Recording Key:** SHA-256 hash of canonical request text

---

### 5. **Database Transactions (Python ↔ SQLite)**

**Pattern:** Context managers with explicit transactions

**Example:**
```python
with closing(_connect()) as conn:
    conn.isolation_level = None
    conn.execute("BEGIN IMMEDIATE")
    try:
        # ... operations
        conn.execute("COMMIT")
    except:
        conn.execute("ROLLBACK")
        raise
```

---

## Data Flows

### Flow 1: Finance Policy Q&A

```
User types question
    ↓
UI → POST /api/chat
    ↓
FastAPI → handler.handle()
    ↓
handler → guard.refusal_for()  [No other employee IDs? OK]
    ↓
handler → run_with_mcp()
    ↓
MCP runtime starts server subprocess
    ↓
agent.answer() starts LangGraph
    ↓
model_step() → Gemini: "What is the meal limit for Grade 3?"
    ↓
Gemini returns function_call: search_handbook(question="meal limit grade 3")
    ↓
tool_step() → MCP server → search_handbook
    ↓
handbook_search.search() embeds question
    ↓
ChromaDB.query() returns 5 passages
    ↓
MCP server returns passages as JSON
    ↓
tool_step() → model_step() with function_response
    ↓
Gemini: "According to FIN-001, the meal limit for Grade 3 is ₹2,500."
    ↓
agent.answer() returns final state
    ↓
handler._add_citations() filters cited rules, adds confidence
    ↓
FastAPI returns JSON response
    ↓
UI displays answer with citations
```

---

### Flow 2: Receipt Submission & Auto-Approval

```
User uploads receipt photo
    ↓
UI → POST /api/chat (image: base64, image_mime: "image/png")
    ↓
handler → receipt_flow.handle_image()
    ↓
receipt_reader.read_receipt()
    ↓
Gemini Vision: Extract {vendor, date, amount, category, printed_text, instructions_found}
    ↓
Save to waiting_claims table
    ↓
Return: "I read this receipt: Vendor: X, Date: Y, Total: Z. Confirm?"
    ↓
---
User clicks "Yes, file it"
    ↓
UI → POST /api/chat (message: "yes, file it")
    ↓
handler → receipt_flow.handle_waiting()
    ↓
Load waiting claim from database
    ↓
claim_decision.decide()
    ↓
Load rule card, employee grade, earlier claims
    ↓
claim_rules.decide_claim() — Check FIN-001, FIN-003, FIN-008
    ↓
claim_decision adds AUTO-001 guardrails
    ↓
Decision: approved, decided_by: AUTO-001
    ↓
claims_store.save_decided_claim() — BEGIN IMMEDIATE transaction
    ↓
  - INSERT INTO claims
  - INSERT INTO claim_checks (6 rows)
  - DELETE FROM waiting_claims
    ↓
  COMMIT
    ↓
Return: "Approved automatically (AUTO-001). Claim EXP-0042 is filed. **Checks made:** ..."
    ↓
UI displays result with rule citations
```

---

### Flow 3: Manager Approval (First-Click-Wins)

```
Claim marked manager_review
    ↓
approvals.request_approval(claim)
    ↓
Generate expiry = now + 48 hours
    ↓
Create token: claim_id.decision.expiry.HMAC-SHA256(payload, key)
    ↓
INSERT INTO approval_requests (claim_id, issued_at, expires_at)
    ↓
Return approve_link and reject_link
    ↓
---
Manager clicks approve_link
    ↓
Browser → GET /approve?t=<token>
    ↓
approvals.check_token() — verify signature, expiry, stored expiry
    ↓
Render confirmation page with claim details
    ↓
Manager clicks Confirm
    ↓
Browser → POST /approve/confirm (token)
    ↓
approvals.decide(token)
    ↓
BEGIN IMMEDIATE transaction
    ↓
links.record_decision(conn, claim_id, "approved")
    ↓
  UPDATE claims
  SET status = 'approved', decided_by = 'manager'
  WHERE claim_id = ? AND status = 'manager_review'
    ↓
  rowcount == 1? First click wins
    ↓
  UPDATE approval_requests SET decision = 'approve', decided_at = now
    ↓
COMMIT
    ↓
Return: "Decision recorded: approved"
```

---

### Flow 4: Evaluation in Replay Mode

```
GitHub Actions: Push event
    ↓
Workflow: Set MODEL_MODE=replay, APP_NOW=fixed_date
    ↓
uv run build_index.py
    ↓
model_mode.embed() checks MODE == replay
    ↓
Load recording from evals/recordings/index/<hash>.json
    ↓
No Gemini call, no API key needed
    ↓
ChromaDB built from saved embeddings
    ↓
---
uv run pytest evals
    ↓
For each case in scenarios.yaml:
    ↓
  run_case() — Execute handler.handle() in temp database
    ↓
  model_mode.generate() checks MODE == replay
    ↓
  Load recording from evals/recordings/<hash>.json
    ↓
  Return saved response (latency, tokens, body)
    ↓
  _judge() — Check actual outcome vs expected
    ↓
  _critical() — Check for wrong auto-approvals, data leaks
    ↓
  Record result: PASS / FAIL / CRITICAL
    ↓
Report: 14 of 14 passed, hallucination rate, cost, latency
```

---

## Design Decisions

### 1. **Why LangGraph for the Agent?**

**Chosen:** LangGraph state machine

**Alternatives considered:**
- Raw Gemini function calling loop
- LangChain AgentExecutor

**Rationale:**
- Explicit state management (messages, steps, tool_results)
- Conditional routing (can limit max AI calls)
- Observable execution (every step recorded)
- Async support for concurrent tool calls
- Clear graph visualization for debugging

---

### 2. **Why MCP for Tool Integration?**

**Chosen:** Model Context Protocol with separate server process

**Alternatives considered:**
- Direct function calls from agent
- OpenAI-style function definitions

**Rationale:**
- **Standard protocol:** Tools portable across AI systems
- **Process isolation:** Server crashes don't corrupt agent state
- **Tool discovery:** Agent learns available tools at runtime
- **Context injection:** `_meta.asker_id` invisible to model, supplied by system
- **Reusability:** Same tools work with other MCP clients

---

### 3. **Why Deterministic Decision Logic?**

**Chosen:** `claim_rules.decide_claim()` pure Python function

**Alternatives considered:**
- Let AI decide approval (with rule citations)
- Hybrid: AI extracts features, code decides

**Rationale:**
- **Auditability:** Every decision traceable to specific rule
- **Correctness:** No hallucination risk in approval logic
- **Testability:** Deterministic unit tests
- **Compliance:** Business rules must be explicit and verifiable
- **Safety:** Auto-approval too critical to delegate to stochastic model

---

### 4. **Why Three-Mode Model Switching?**

**Chosen:** `model_mode.py` wraps all Gemini calls

**Alternatives considered:**
- VCR.py for HTTP mocking
- Pytest fixtures for per-test mocking

**Rationale:**
- **Single configuration point:** One env var controls all calls
- **Zero-cost CI/CD:** Replay mode runs on GitHub with no API key
- **Deterministic tests:** Same inputs always produce same outputs
- **Realistic recordings:** Saved from actual Gemini, not mocks
- **Easy iteration:** Record once, replay thousands of times

---

### 5. **Why HMAC Signatures for Approval Links?**

**Chosen:** HMAC-SHA256 with secret key

**Alternatives considered:**
- JWT (JSON Web Tokens)
- Symmetric encryption
- Database-only validation (no signature)

**Rationale:**
- **Simplicity:** Standard library `hmac` module
- **Stateless validation:** Can verify signature without database lookup
- **Timing-safe comparison:** `hmac.compare_digest()` prevents timing attacks
- **No library dependencies:** No need for PyJWT
- **Tamper-proof:** Changing any part invalidates signature

---

### 6. **Why First-Click-Wins Transaction?**

**Chosen:** Guarded UPDATE with status check inside IMMEDIATE transaction

**Alternatives considered:**
- SELECT then UPDATE (race condition)
- Unique constraint on approval_requests (doesn't prevent duplicate decisions)

**Rationale:**
- **Exactly-once semantics:** Only first click changes claim status
- **No duplicate approvals:** Second manager can't override first
- **Race condition free:** Transaction isolation prevents concurrent updates
- **Idempotent links:** Can click same link twice, only first counts
- **Clear outcome:** `rowcount` unambiguously reports success

---

### 7. **Why ChromaDB Instead of Alternatives?**

**Chosen:** ChromaDB with cosine similarity

**Alternatives considered:**
- Pinecone (cloud-hosted)
- Weaviate (more complex)
- FAISS (lower-level)

**Rationale:**
- **Persistent local storage:** No cloud dependency
- **Simple API:** `add()`, `query()` sufficient for RAG
- **Embedding-agnostic:** Works with any vector dimension
- **Metadata support:** Store rule_id, title, text with embeddings
- **Small dataset:** 13 rules, no need for distributed system

---

## Module Breakdown

### Module 1: Foundations
- FastAPI server (`main.py`)
- Employee data endpoint
- Chat endpoint skeleton
- Static frontend serving

### Module 2: RAG & Citations
- Handbook indexing (`build_index.py`)
- Semantic search (`handbook_search.py`)
- Citation filtering (`handler._add_citations()`)
- Confidence scoring (verified/partial/unsure)

### Module 3a: Claims Query Tool
- MCP server setup (`finnacle_mcp_server/server.py`)
- `get_my_expense_claims` tool
- Database creation (`claims_store.py`)
- Context injection (`_meta.asker_id`)

### Module 3b: AI Agent & Privacy
- LangGraph agent (`agent.py`)
- Model interface (`model_tools.py`)
- Privacy guard (`guard.py`)
- Pre-AI refusal logic

### Module 4: Receipt Processing & Decision
- Receipt OCR (`receipt_reader.py`)
- Receipt workflow (`receipt_flow.py`)
- Waiting claims table
- Claim decision logic (`claim_decision.py`, `claim_rules.py`)
- AUTO-001 guardrails

### Module 5: Manager Approval
- HMAC link generation (`links.py`)
- Approval logic (`approvals.py`)
- Approval pages (`approval_pages.py`)
- First-click-wins transaction

### Module 6: Evaluation & CI/CD
- Evaluation scenarios (`evals/scenarios.yaml`)
- Eval runner (`evals/test_evals.py`)
- Model mode switch (`model_mode.py`)
- Replay mode recordings
- GitHub Actions workflow

---

## Security Architecture

### Defense in Depth

**Layer 1: Input Validation**
- Image type checking (PNG/JPEG/WebP only)
- Pydantic models for API requests
- MCP tool input validation

**Layer 2: Pre-AI Guards**
- `guard.py` blocks cross-employee queries
- Executed before any AI call
- Zero-token privacy enforcement

**Layer 3: AI Grounding**
- RAG limits AI to retrieved passages
- Citation filtering removes hallucinated rules
- Confidence scoring flags uncertain answers

**Layer 4: Code-Based Decisions**
- `claim_rules.py` pure Python logic
- Deterministic rule evaluation
- No AI in approval path

**Layer 5: Guardrails**
- AUTO-001 checks (category, amount, prompt injection)
- Flagging for suspicious receipts
- Manager review for edge cases

**Layer 6: Cryptographic Security**
- HMAC-SHA256 signatures for approval links
- Timing-safe signature comparison
- Expiry timestamps

**Layer 7: Transaction Safety**
- First-click-wins pattern
- ACID transactions
- Foreign key constraints

---

## Observability & Debugging

### Execution Tracing

**Step Recording:**
```python
steps = [
  {"kind": "check", "title": "...", "detail": "..."},
  {"kind": "ai", "title": "...", "tokens": N, "seconds": T},
  {"kind": "tool", "title": "...", "data": {...}, "seconds": T},
  {"kind": "refusal", "title": "...", "detail": "..."}
]
```

**LangSmith Integration:**
- Optional tracing to LangSmith dashboard
- Chain-of-thought visibility
- Token usage tracking
- Error logging

**Model Call Logging:**
- File path: `FINNACLE_MODEL_LOG` env var
- One JSON line per call
- Fields: kind, key, outcome, latency, tokens
- Used by eval metrics reporting

---

## Performance Characteristics

### Latency Breakdown (Typical Q&A)

| Stage | Time | Cumulative |
|-------|------|------------|
| API handling | ~10 ms | 10 ms |
| Privacy guard | ~1 ms | 11 ms |
| Agent model call 1 | ~2.5 s | 2.5 s |
| ChromaDB embedding | ~0.3 s | 2.8 s |
| ChromaDB query | ~50 ms | 2.85 s |
| Agent model call 2 | ~1.2 s | 4.05 s |
| Citation filtering | ~5 ms | 4.055 s |
| **Total** | | **~4.0 s** |

**Bottlenecks:**
- Gemini API latency (2-3 seconds per call)
- Embedding generation for search (~300 ms)

**Not optimized for:**
- High concurrency (single SQLite write lock)
- Large-scale deployments (subprocess MCP server)
- Multi-region (no distributed components)

---

## Scalability Considerations

### Current Limitations

1. **SQLite Write Serialization**
   - Single-process write lock
   - Not suitable for concurrent claims submission

2. **MCP Subprocess Model**
   - One server per FastAPI worker
   - Workers can't share MCP connections

3. **In-Memory ChromaDB**
   - Index loaded on startup
   - Memory proportional to embedding count

### Scaling Strategies (Future)

1. **Database:** Migrate to PostgreSQL for concurrent writes
2. **MCP:** Use network transport (HTTP/WebSocket) instead of stdio
3. **ChromaDB:** Deploy standalone server with multiple clients
4. **Caching:** Redis for employee data, waiting claims
5. **Load Balancing:** Multiple API servers behind nginx

---

**End of Architecture Document**
