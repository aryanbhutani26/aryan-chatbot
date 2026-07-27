# Frontend Architecture

## Technology Stack

| Component        | Technology              |
| ---------------- | ----------------------- |
| Framework        | Next.js 15 (App Router) |
| Language         | TypeScript              |
| Styling          | Tailwind CSS            |
| UI Components    | shadcn/ui               |
| Icons            | Lucide React            |
| Animations       | Framer Motion           |
| State Management | Zustand                 |
| Data Fetching    | TanStack Query          |
| Forms            | React Hook Form + Zod   |
| PWA              | next-pwa                |
| HTTP Client      | Fetch API               |
| Theme            | next-themes             |

---

# Frontend Directory Structure

```text
frontend/
│
├── app/
│   ├── (chat)/
│   │   ├── page.tsx
│   │   └── layout.tsx
│   │
│   ├── layout.tsx
│   ├── globals.css
│   └── providers.tsx
│
├── components/
│   ├── ui/
│   ├── common/
│   └── layout/
│
├── features/
│   ├── chat/
│   │   ├── components/
│   │   ├── hooks/
│   │   ├── services/
│   │   ├── store/
│   │   ├── types/
│   │   └── utils/
│   │
│   ├── conversation/
│   │   ├── components/
│   │   ├── hooks/
│   │   ├── services/
│   │   └── types/
│   │
│   └── memory/
│       ├── components/
│       ├── hooks/
│       └── services/
│
├── lib/
│   ├── api/
│   ├── constants/
│   ├── utils/
│   └── validators/
│
├── hooks/
│
├── services/
│
├── store/
│
├── types/
│
├── public/
│
└── middleware.ts
```

---

# Folder Responsibilities

## app/

Contains only routing and layouts.

Responsibilities:

* App Router pages
* Layouts
* Global providers
* Metadata

Business logic should never exist here.

---

## components/

Contains reusable UI components.

Examples:

* Button
* Input
* Avatar
* Chat Bubble
* Loading Indicator
* Markdown Renderer

These components should remain completely generic.

---

## features/

Contains all feature-specific code.

Each feature owns its:

* Components
* Hooks
* Services
* Types
* Utilities
* Local state

This prevents business logic from spreading across the application.

---

## lib/

Contains application-wide utilities.

Examples:

* API client
* Environment configuration
* Constants
* Helper functions
* Validation schemas

---

## hooks/

Reusable custom React hooks that are not tied to a specific feature.

Examples:

* useDebounce
* useMediaQuery
* useOnlineStatus

---

## services/

Contains shared services.

Examples:

* API configuration
* Streaming helpers
* Error handling

---

## store/

Contains global Zustand stores.

Only truly global state should exist here.

Examples:

* Theme
* Application settings
* Current conversation state

Feature-specific state should remain inside its respective feature.

---

## types/

Global TypeScript interfaces shared across multiple features.

---

# Primary Features

## Chat

Responsible for the complete messaging experience.

Includes:

* Message list
* Chat input
* Streaming responses
* Typing indicator
* Markdown rendering

---

## Conversation

Responsible for conversation management.

Includes:

* Conversation history
* Conversation summaries
* Creating new conversations
* Loading previous conversations

---

## Memory

Responsible for displaying memory-related information if exposed in future versions.

No business logic is performed here; it only presents data received from the backend.

---
## Polish the small things
Small details create trust: 
Add things like smooth streaming response. 
Autoscrolling that does not jump, 
Graceful loading states
Helpful Empty States
Natural typing indicators
Responsive layouts
Good Typographic and spacing
Subtle animations that enhance, not distract
Keyboard shortcuts and accessibility (ARIA labels, focus management)

# Architectural Principles

1. Organize the application around features instead of pages.
2. Keep routing separate from business logic.
3. Keep UI components generic and reusable.
4. Feature modules should own their own state, hooks, services, and types.
5. Communicate with the backend only through service layers.
6. Never place API calls directly inside page components.
7. Keep the frontend independent of LangGraph, Qdrant, or any AI implementation details.
8. The frontend should focus solely on presenting a seamless conversational experience while the backend remains responsible for all AI orchestration and memory management.
