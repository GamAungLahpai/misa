## Frontend Requirements

### Technology Stack

- React (JavaScript and JSX)
- Vite
- Tailwind CSS
- Lucide React
- React Markdown and Remark GFM

### Functional Requirements

- Create and manage conversation sessions.
- View, search, rename, and delete previous conversations.
- Retrieve conversation history from the backend.
- Render Markdown-formatted AI responses.
- Copy assistant responses.
- Persist conversation identifiers and appearance preferences locally.

### UI and UX Requirements

- Minimalist, professional interface inspired by modern AI chat applications.
- Collapsible conversation history sidebar.
- Light, dark, and system appearance modes.
- Responsive desktop and mobile layouts.
- Multiline, auto-resizing message composer.
- Enter to submit and Shift+Enter for a new line.
- Animated waiting indicator during AI processing.
- Progressive text reveal with a typing effect.
- Intelligent automatic scrolling.
- Accessible controls and clear error states.
- No decorative stickers, emojis, or unnecessary visual elements.

### Integration Requirements

- Communicate exclusively with the Flask REST API.
- Keep conversation memory and academic context within the backend.
- Maintain conversation titles and identifiers in browser localStorage.
- Display a persistent notice identifying MISA as an independent
  prototype using simulated student feedback.

### MVP Limitations

- Progressive text rendering is a frontend animation rather than
  native LLM token streaming.
- Conversation history is associated with the current browser.
- User authentication is outside the initial scope.