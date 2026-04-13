# Learning Assistant — Project Context

## What This Project Is

A personal daily learning assistant for a Masters thesis student (AI/ML + Java developer) with limited time. The system:
- Recommends a daily LeetCode problem adapted to available time and expertise
- Recommends a daily 5-minute tech read for upskilling (summarized from a real web article, with link to source)
- Lets the user log a daily journal (what they did, what they learned)
- Generates a weekend review with an LLM summarizing the week and giving honest feedback
- Tracks history so nothing repeats
- Tracks feedback/ratings to tune future recommendations via topic affinity scores

## How We Collaborate

**Write the code, but always explain what you are doing and why.**

The correct collaboration pattern:
1. Write the code
2. Explain every meaningful decision — what each piece does, why it's structured that way, what the alternatives were
3. Highlight any new concepts, patterns, or tradeoffs the user hasn't seen before
4. If the user asks a question about the code, explain it clearly before moving on

The goal is that the user understands what was built, not just that it works.

## Tech Stack

- **Backend**: Python, FastAPI, SQLAlchemy (async), Alembic, asyncpg
- **Database**: PostgreSQL
- **AI**: OpenAI API (`gpt-4o-mini`) — manual agentic tool-use loop using OpenAI function calling
- **Web Search**: Tavily API — used by Read Agent to find real articles
- **Frontend**: React, TypeScript, Vite
- **Streaming**: Server-Sent Events (SSE) for agent progress updates

## User Profile

- Masters thesis student — limited daily time, high motivation
- AI/ML and Java developer — comfortable with Python/Java, learning web/full-stack
- Wants to build consistent learning habits around LeetCode and tech reading
- New to FastAPI and React

## Architecture

```
React SPA → FastAPI Backend → Agent Layer (OpenAI) → PostgreSQL
                                    ↓
                          Tavily (web search) + page fetcher
```

Three agents, each using a manual OpenAI function-calling tool-use loop:
- **LeetCode Agent** — picks today's problem based on time, history, topic scores
- **Tech Read Agent** — finds a real article via web search, fetches + summarizes it into a 5-min read, stores source URL
- **Weekend Review Agent** — runs Saturdays, reads journal + completions, generates summary + coaching feedback

## Learning Tracks (for Tech Reads)

Tech reads are not random — they follow structured **learning tracks** the user is progressing through. Each track is a sequence of concepts in order.

Example tracks for this user:
- **LLMs & GenAI** — attention → BERT → GPT → fine-tuning → RAG → agents (thesis-relevant)
- **Java Backend Patterns** — virtual threads → CompletableFuture → reactive → concurrency patterns
- **ML Systems / MLOps** — experiment tracking → model serving → feature stores → monitoring

### How the Read Agent uses tracks:
1. `get_active_tracks(user_id)` — which tracks is the user currently on
2. `get_next_item(user_id, track_id)` — next uncompleted concept in the track
3. `search_web(concept + query)` — Tavily search for real articles on that concept
4. `fetch_page(url)` — fetch and clean the best article's content
5. LLM summarizes into a 5-minute read, stores it with source URL
6. `commit_recommendation` — persists summary + source_url + source_title

Frontend shows the 5-min summary with a "Source: [article title] →" link at the bottom.

## Data Models

### Core tables
- `users` — id (UUID), created_at, timezone (String 50), expertise_level (String 20), daily_minutes (Integer)
- `problems` — id (UUID), slug (String 200, unique), title (String 300), difficulty (String 10), topics (ARRAY String), avg_time_mins (Integer), url (String 500)
- `daily_sessions` — id (UUID), user_id (FK), session_date (Date), available_mins (Integer), agent_reasoning (JSONB), created_at
- `recommendations` — id (UUID), session_id (FK), user_id (FK), rec_type (String 10), problem_id (FK nullable), agent_rationale (Text nullable), created_at
- `feedback` — id (UUID), recommendation_id (FK), user_id (FK), rating (Integer nullable), completed (Boolean), difficulty_felt (String 10 nullable), note (Text nullable), created_at
- `topic_scores` — id (UUID), user_id (FK), topic (String), score (Float), sample_count (Integer), last_updated (DateTime)

### Learning track tables
- `tracks` — id (UUID), title (String), description (Text), tags (ARRAY String)
- `track_items` — id (UUID), track_id (FK), position (Integer), concept (String), title (String)
- `user_tracks` — id (UUID), user_id (FK), track_id (FK), status (String: active/paused/completed)
- `track_progress` — id (UUID), user_id (FK), track_item_id (FK), completed (Boolean), rating (Integer nullable), completed_at (DateTime nullable)

### Reads table (generated per recommendation, not pre-seeded)
- `reads` — id (UUID), summary (Text), source_url (String), source_title (String), source_type (String: web/generated), concept (String), track_item_id (FK nullable), fetched_at (DateTime)

### Journal tables
- `journal_entries` — id (UUID), user_id (FK), entry_date (Date), content (Text), tags (ARRAY String), created_at
- `weekly_reviews` — id (UUID), user_id (FK), week_start (Date), summary (Text), feedback (Text nullable), raw_context (JSONB), generated_at

### Model files (all complete)
- `models/user.py` — User
- `models/problem.py` — Problem
- `models/session.py` — DailySession
- `models/recommendation.py` — Recommendation
- `models/feedback.py` — Feedback
- `models/topic_score.py` — TopicScore
- `models/journal_entry.py` — JournalEntry
- `models/weekly_review.py` — WeeklyReview
- `models/track.py` — Track, TrackItem, UserTrack, TrackProgress
- `models/read.py` — Read

## Topic Scoring Formula

Exponential decay weighted average across feedback history:

```
weight_i = 0.85 ^ i        (i = age rank, 0 = most recent)
contribution:
  liked (3)    → +1.0 * weight_i
  neutral (2)  → 0.0
  disliked (1) → -1.0 * weight_i
  too_hard     → additional -0.3 * weight_i
  too_easy     → additional -0.1 * weight_i
  completed    → additional +0.2 * weight_i

final_score = sum(contributions) / sum(weights)   # normalized [-1, 1]
```

Recalculated synchronously on every feedback submission.

## API Endpoints

```
POST   /api/users
GET    /api/users/{user_id}
PATCH  /api/users/{user_id}

POST   /api/sessions
GET    /api/sessions/{session_id}
POST   /api/sessions/{session_id}/recommendations/generate  ← SSE stream

POST   /api/feedback
PATCH  /api/feedback/{feedback_id}

GET    /api/tracks                        list all tracks
POST   /api/users/{user_id}/tracks        enroll in a track
GET    /api/users/{user_id}/tracks        user's active tracks + progress

POST   /api/journal
GET    /api/journal?week=

GET    /api/reviews
GET    /api/reviews/latest
POST   /api/reviews/generate

GET    /api/analytics/topic-scores
GET    /api/analytics/streak
```

## Frontend Pages

- `/` Dashboard — time input, daily recommendations (problem card + read card with source link), feedback UI, journal prompt
- `/tracks` — browse and enroll in learning tracks, see progress per track
- `/history` — all past problems and reads, filterable
- `/journal` — text editor + tags, past entries timeline
- `/review` — weekly review cards (summary + feedback)
- `/profile` — expertise, default time, topic affinity chart
- `/stats` — streak heatmap, completion rate (low priority)

## Folder Structure

```
learning-assistant/
  backend/
    main.py
    config.py
    database.py
    models/          user, problem, read, session, recommendation, feedback,
                     topic_score, track, track_item, user_track, track_progress,
                     journal_entry, weekly_review
    schemas/         pydantic request/response models
    routers/         users, sessions, recommendations, feedback, tracks, journal, reviews, analytics
    services/        user_service, history_service, feedback_service, topic_score_service, track_service
    agents/
      base_agent.py           ← manual agentic loop runner (most critical)
      leetcode_agent.py       ← system prompt + tool definitions
      read_agent.py           ← uses Tavily search + page fetch + summarize
      weekend_review_agent.py
      orchestrator.py         ← runs agents concurrently, handles SSE
      tools/
        history_tools.py
        scoring_tools.py
        pool_tools.py         ← for LeetCode candidates
        track_tools.py        ← get_active_tracks, get_next_item, get_track_progress
        web_tools.py          ← search_web (Tavily), fetch_page
        time_tools.py
        commit_tools.py
    data/
      seed_problems.py        ← load from community JSON dataset
      seed_tracks.py          ← define track structure (not content — content is fetched live)
    migrations/               alembic
  frontend/
    src/
      pages/
      components/
      hooks/
      api/
      types/
  docker-compose.yml
```

## Build Phases

### Phase 1 — Project Scaffolding ✅ COMPLETE
- `backend/main.py` — FastAPI app with lifespan, health check at GET /health
- `backend/config.py` — pydantic-settings BaseSettings, reads from .env
- `backend/database.py` — async SQLAlchemy engine, AsyncSession, Base, get_session dependency
- `docker-compose.yml` — PostgreSQL container on port 5432
- `.env` — DATABASE_URL, OPENAI_API_KEY, TAVILY_API_KEY, APP_ENV

### Phase 2 — Database Models + Migrations ✅ COMPLETE
- All 10 model files written (see model files list above)
- `models/__init__.py` — imports all models so Alembic can detect them
- `migrations/env.py` — configured for async SQLAlchemy
- migrations generated and applied — all 13 tables created in PostgreSQL
- `data/seed_problems.py` — 100 curated LeetCode problems seeded
- `data/seed_tracks.py` — 3 tracks, 30 items seeded (LLMs & GenAI, Java Backend Patterns, ML Systems & MLOps)

### Phase 3 — Core CRUD APIs
Users, sessions, recommendations (manual create), feedback, tracks endpoints. No agent yet. Test with curl or HTTPie.

### Phase 4 — Topic Score Service
Implement the decay-weighted scoring logic. Wire it to trigger on feedback submission.

### Phase 5 — Agent Core
Build `base_agent.py`: the manual OpenAI function-calling loop. Build all tool handlers. Test with a mock agent.

### Phase 6 — LeetCode Agent
Write system prompt and tool definitions. Wire into orchestrator. Add SSE streaming endpoint.

### Phase 7 — Tech Read Agent
Tavily search + page fetch + LLM summarize flow. Track-aware recommendation. Run both agents concurrently with asyncio.gather.

### Phase 8 — Journal Module
Journal entry CRUD. Weekend Review agent. Cron trigger or manual endpoint.

### Phase 9 — React Frontend (Dashboard)
Vite + React + TypeScript setup. API client. Dashboard with SSE hook. Problem card, read card (with source link), feedback UI.

### Phase 10 — React Frontend (Remaining Pages)
Tracks page, History, Journal, Review, Profile with topic chart.

## Key Concepts to Teach (in order)

- FastAPI app factory pattern, lifespan, dependency injection
- SQLAlchemy async sessions, relationship loading
- Alembic migration workflow
- Pydantic v2 schemas vs ORM models
- OpenAI API message structure, function calling, finish_reason
- Manual agentic loop: how to dispatch tool calls and feed results back
- OpenAI function/tool definition schema (JSON Schema format)
- Tavily API usage for web search in agents
- SSE in FastAPI (StreamingResponse + EventSourceResponse)
- React hooks, useEffect, fetch vs EventSource
- TypeScript types for API responses
