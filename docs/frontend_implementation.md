# Frontend Implementation

[Documentation Index](README.md)

## Overview

The MISA frontend provides a minimalist conversational interface
for academic guidance. It communicates with the Flask backend
through REST APIs while leaving AI orchestration, retrieval,
and conversation memory to the backend services.

## Technology Stack

| Technology | Purpose |
|---|---|
| React | Component-based user interface |
| JavaScript | Application logic |
| Vite | Development and build tooling |
| Tailwind CSS | Styling and responsive design |
| Lucide React | Interface icons |
| React Markdown | Assistant response rendering |
| Remark GFM | Extended Markdown support |

## Project Structure

```text
frontend/
├── src/
│   ├── components/
│   │   ├── chat/
│   │   │   ├── ChatInput.jsx
│   │   │   ├── ChatMessage.jsx
│   │   │   ├── ChatWindow.jsx
│   │   │   ├── ThinkingIndicator.jsx
│   │   │   └── WelcomeScreen.jsx
│   │   ├── layout/
│   │   │   ├── Header.jsx
│   │   │   └── Sidebar.jsx
│   │   └── ui/
│   │       ├── ConfirmDialog.jsx
│   │       └── ThemeToggle.jsx
│   ├── hooks/
│   │   ├── useChat.js
│   │   ├── useTheme.js
│   │   └── useTypewriter.js
│   ├── services/
│   │   ├── chatApi.js
│   │   └── sessionStorage.js
│   ├── styles/
│   │   └── index.css
│   ├── App.jsx
│   └── main.jsx
├── package.json
├── package-lock.json
└── vite.config.js
```

## Component Architecture

```mermaid
flowchart TD
    A[App]
    A --> H[Header]
    A --> S[Sidebar]
    A --> C[Chat Window]
    C --> W[Welcome Screen]
    C --> M[Chat Messages]
    C --> T[Thinking Indicator]
    A --> I[Chat Input]

    A --> HC[useChat]
    A --> HT[useTheme]
    M -.-> HW[useTypewriter]

    HC --> API[Chat API]
    HC --> LS[Browser Local Storage]
    API --> F[Flask Backend]
```

The frontend separates presentation components, application
state, API communication, and browser persistence.

## Backend Integration

The frontend communicates exclusively with the Flask REST API.

During local development, Vite forwards `/api` requests to
the Flask backend at `http://127.0.0.1:5000`.

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/chat/sessions` | Create conversation |
| GET | `/api/chat/sessions/{id}` | Retrieve session |
| GET | `/api/chat/sessions/{id}/messages` | Retrieve messages |
| POST | `/api/chat/sessions/{id}/chat` | Submit question |
| DELETE | `/api/chat/sessions/{id}` | Delete conversation |

## Conversation Flow

```mermaid
sequenceDiagram
    participant U as Student
    participant R as React
    participant F as Flask
    participant A as AI Service
    participant D as SQLite

    U->>R: Submit question
    R->>R: Display waiting indicator
    R->>F: POST chat request
    F->>D: Store user message
    F->>A: Process question
    A-->>F: Generated answer
    F->>D: Store assistant message
    F-->>R: JSON response
    R->>R: Progressive text reveal
    R-->>U: Display answer
```

## State and Persistence

The frontend uses React Hooks to manage conversation state,
appearance preferences, and response animation.

Conversation messages and academic context are managed by
the backend. Browser localStorage maintains conversation
identifiers, titles, and appearance preferences.

## User Experience

The interface follows modern conversational application
design principles:

- Minimalist conversation layout.
- Collapsible conversation history sidebar.
- Light, dark, and system appearance modes.
- Responsive layout.
- Markdown-formatted assistant responses.
- Animated waiting indicator.
- Progressive response rendering.

The welcome screen provides a direct entry point into
academic conversations without hardcoded suggestion cards.

## Response Rendering

The backend returns a complete JSON response.

The frontend uses a typewriter effect to progressively
display the generated answer after receiving it.

This separates response presentation from AI processing
without requiring changes to the backend communication protocol.

## Dependencies

Frontend dependencies are managed independently of Python
dependencies through `package.json` and `package-lock.json`.

## Limitations

- Progressive response rendering is not native token streaming.
- Conversation discovery is browser-local.
- User authentication is outside the MVP scope.
- The Vite development proxy is intended for local development.