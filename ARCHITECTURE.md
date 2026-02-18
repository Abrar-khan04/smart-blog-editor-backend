# Architecture Overview

## Project Structure

```
Block-Editorrr/
├── Backend/
│   ├── app/
│   │   ├── main.py          # FastAPI app, routes, CORS, AI endpoint
│   │   ├── models.py        # Pydantic schemas (request/response validation)
│   │   └── database.py      # SQLAlchemy ORM models, DB engine, session
│   ├── .env                 # API keys (gitignored)
│   ├── requirements.txt     # Python dependencies
│   └── blog.db              # SQLite database (auto-created at runtime)
│
├── Frontend/
│   ├── src/
│   │   ├── components/
│   │   │   └── Editor/
│   │   │       ├── Editor/
│   │   │       │   ├── Editor.jsx      # Main Lexical editor with plugins
│   │   │       │   ├── Toolbar.jsx     # Formatting toolbar (block + inline)
│   │   │       │   ├── EditorTheme.js  # Lexical class → Tailwind mapping
│   │   │       │   └── Editor/
│   │   │       │       └── AIPanel.jsx # AI assistant floating panel
│   │   │       └── sidebar/
│   │   │           └── Sidebar.jsx     # Navigation + pages list + CRUD
│   │   ├── store/
│   │   │   └── useEditorStore.js       # Zustand global state (all API calls)
│   │   ├── hooks/
│   │   │   └── useDebounce.js          # Custom debounce hook (DSA logic)
│   │   ├── App.jsx                     # Root layout (Sidebar + Editor)
│   │   ├── main.jsx                    # React entry point
│   │   └── index.css                   # Tailwind imports + base styles
│   ├── tailwind.config.js
│   └── postcss.config.js
│
├── README.md
└── ARCHITECTURE.md
```

## Design Decisions

### Why Lexical over Draft.js / Slate?

- First-class JSON serialization — content stored and restored without loss
- Tree-based node architecture for extensibility (custom nodes, plugins)
- Maintained by Meta with active community support
- Plugin system allows incremental features (lists, code, history)

### Why Zustand over Redux / Context API?

- Minimal boilerplate — no reducers, action creators, providers, or dispatchers
- Direct store access with `get()` inside async actions (no thunks needed)
- Smaller bundle (~1KB vs Redux's ~7KB)
- Simple API: `create((set, get) => ({ ... }))` handles everything

### Why custom useDebounce hook?

- Demonstrates understanding of React hooks, closures, and cleanup
- Simple implementation: `setTimeout` + `clearTimeout` on effect cleanup
- No external dependency needed for this use case
- Configurable delay (currently 2000ms)

### Component Separation (Single Responsibility)

- **Editor.jsx** — Lexical setup, plugin composition, config (composition root)
- **Toolbar.jsx** — Formatting UI only, dispatches Lexical commands
- **AIPanel.jsx** — AI feature fully isolated from editor logic
- **Sidebar.jsx** — Navigation + CRUD, independent of editor internals
- **useEditorStore.js** — All API calls centralized, UI components stay pure

### Data Flow

```
User Types
    → Lexical OnChangePlugin
    → setContent(json) [Zustand]
    → useDebounce(content, 2000ms) [Custom Hook]
    → autoSave() [Zustand action]
    → PATCH /api/posts/{id} [FastAPI]
    → SQLite (JSON column)

Sidebar ←── fetchPosts() ←── autoSave()/createDraft()/deletePost() refresh
```

### Backend Architecture

- **Separation of concerns**: `models.py` handles validation (Pydantic), `database.py` handles ORM (SQLAlchemy), `main.py` handles routing (FastAPI)
- **Dependency injection**: `get_db()` yields a session per request, ensuring proper cleanup
- **CORS middleware**: Allows frontend (port 5173) to communicate with backend (port 8000)
- **AI endpoint**: Lazy-imports `google.generativeai` to avoid startup cost when AI isn't used
