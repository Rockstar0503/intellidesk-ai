# IntelliDesk AI: Project Guide

## How it works
React (screens) sends a request with a JWT token → FastAPI checks the input and the user's role → SQLAlchemy reads or writes PostgreSQL → FastAPI replies with JSON.

For an AI suggestion, the backend turns the ticket and help articles into embeddings, picks the closest article (keyword search is the fallback), and sends both to the Groq LLM. The result is saved and reused.

## Folders and files
| Path (in backend/app) | Purpose |
| --- | --- |
| main.py | Starts the app and connects the routes |
| models.py | Database tables |
| schemas.py | Input and output validation |
| ai.py | Article search and the Groq call |
| mailer.py | Sends or mocks the reset code |
| core/database.py | Database connection |
| core/security.py | Password hashing and JWT |
| api/auth.py, password.py | Register, login, logout, reset |
| api/tickets.py | Tickets, status, comments, assignment, AI |
| api/history.py, attachments.py | Timeline, internal notes, files |
| api/users.py, lookups.py, articles.py | Admin features |
| api/stats.py, notifications.py | Charts and alerts |

`frontend/src/App.jsx` is the main screen; the other `.jsx` files are its parts. `App.css` holds the styles.

## Database diagram
```mermaid
erDiagram
    users ||--o{ tickets : raises
    users ||--o{ comments : writes
    users ||--o{ internal_notes : writes
    users ||--o{ ticket_history : causes
    users ||--o{ notifications : receives
    users ||--o| user_profiles : has
    users ||--o| session_versions : has
    users ||--o{ password_resets : requests
    departments ||--o{ user_profiles : contains
    support_teams ||--o{ user_profiles : contains
    tickets ||--o{ comments : has
    tickets ||--o{ internal_notes : has
    tickets ||--o{ ticket_history : has
    tickets ||--o{ attachments : has
    tickets ||--o{ notifications : about
    tickets ||--o| ticket_assignments : has
    tickets ||--o| ticket_categories : has
    tickets ||--o| suggestions : gets
    categories ||--o{ ticket_categories : labels
    users ||--o{ ticket_assignments : "is assigned"
```
`articles` stands alone: it is the knowledge base used for search.

## Ticket status
New → In Progress → Resolved → Closed. In Progress can move to Waiting for User and back. The requester can reopen a Resolved ticket.

## Known limits
No database migrations, no pagination, embeddings are recalculated for each suggestion, and the frontend has no automated tests.
