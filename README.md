# Smart Blog Editor

A Notion-style block editor with AI capabilities, built with React, Lexical, Zustand, and FastAPI.

![Tech Stack](https://img.shields.io/badge/React-19-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-Python-green) ![SQLite](https://img.shields.io/badge/SQLite-DB-orange)

## Features

- **Rich Text Editor** — Lexical-based with Bold, Italic, Headings, Lists, Code, Quote
- **Auto-Save** — Intelligent debounced saving (2s delay)
- **Multi-Page Sidebar** — Create, switch, delete pages (Notion-style)
- **AI Assistant** — Generate summaries & fix grammar via Gemini API
- **Draft/Publish** — Full post lifecycle management

## Setup Instructions

### Backend

```bash
cd Backend
pip install -r requirements.txt

# Add your Gemini API key
echo GEMINI_API_KEY=your_key_here > .env

# Start server
python -m uvicorn app.main:app --reload
```

### Frontend

```bash
cd Frontend
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173)

## Auto-Save Logic

The auto-save uses a **custom debouncing algorithm** (not a library):

```
User Types → Zustand setContent() → useDebounce(content, 2000ms) → autoSave() → PATCH /api/posts/{id}
```

1. Every keystroke updates Zustand's `content` state via Lexical's `OnChangePlugin`
2. A custom `useDebounce` hook delays the value by 2 seconds using `setTimeout` + `clearTimeout`
3. When `debouncedContent` changes, `autoSave()` fires a PATCH request
4. If the user keeps typing, the timer resets — preventing API spam
5. Visual indicators show: Ready → Saving → Saved → Error

This ensures we only save when the user **pauses typing**, not on every keystroke.

## Database Schema

**Why SQLite?**

- Zero configuration, no external DB server needed
- Single file (`blog.db`) — easy to develop and demo
- SQLAlchemy ORM makes switching to PostgreSQL trivial in production

**Schema Design:**

| Column       | Type     | Purpose                                        |
| ------------ | -------- | ---------------------------------------------- |
| `id`         | UUID     | Unique identifier (auto-generated)             |
| `title`      | String   | Post title                                     |
| `content`    | JSON     | Lexical editor state (stored as JSON, not HTML) |
| `status`     | String   | "draft" or "published"                         |
| `created_at` | DateTime | Auto-set on creation                           |
| `updated_at` | DateTime | Auto-updated on every save                     |

**Why JSON for content?** Storing Lexical's JSON state (not HTML) means we can reload the exact editor state without data loss — preserving formatting, selection, and structure.

## API Endpoints

| Method | Endpoint                  | Description                  |
| ------ | ------------------------- | ---------------------------- |
| POST   | `/api/posts/`             | Create a new draft           |
| PATCH  | `/api/posts/{id}`         | Update content (auto-save)   |
| GET    | `/api/posts/{id}`         | Get a single post            |
| GET    | `/api/posts/`             | List all posts               |
| DELETE | `/api/posts/{id}`         | Delete a post                |
| POST   | `/api/posts/{id}/publish` | Publish a post               |
| POST   | `/api/ai/generate`        | AI summary/grammar fix       |

## Tech Stack

| Layer    | Technology       | Why                                               |
| -------- | ---------------- | ------------------------------------------------- |
| Editor   | Lexical          | Framework-level control, JSON-first state          |
| State    | Zustand          | Minimal boilerplate, great async support           |
| Styling  | Tailwind CSS     | Utility-first, rapid UI development                |
| Backend  | FastAPI          | Async Python, auto OpenAPI docs                    |
| Database | SQLite + SQLAlchemy | Simple, portable, ORM-ready                     |
| AI       | Gemini API       | Free tier, fast responses                          |
