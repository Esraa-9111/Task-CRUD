# Task API with FastAPI & Supabase Auth

A secure REST API for task management built with **FastAPI** and **Supabase**, featuring JWT-based authentication, role-based route protection, and full CRUD operations.

<img width="1483" height="389" alt="image" src="https://github.com/user-attachments/assets/a4525c43-a3d4-477c-b91c-805aecb915a2" />

*Interactive Swagger UI showing the auth endpoints — Login, Signup, and Logout with JWT bearer authentication*

## Features

- **🔐 JWT Authentication** — Sign up, login, and logout powered by Supabase Auth
- **🛡️ Route Protection** — Public lobby vs. protected routes with automatic token verification
- **✅ Task Management** — Full CRUD operations for tasks (Create, Read, Update, Delete)
- **📚 Auto-generated Docs** — Interactive Swagger UI with "Authorize" button for easy testing
- **🗄️ Database Integration** — SQLite (easily switchable to PostgreSQL)

### Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd flyrank_ai

# Create virtual environment
cp .env.example .env
&& docker compose up --build

```

### Environment Variables

Create a `.env` file in the root directory:

```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key-here
```

### Run the Server

```bash
uvicorn main:app --reload --port 8000
```

Visit `http://localhost:8000/docs` for interactive API documentation.

## API Endpoints

### 🔓 Public Routes (No Auth Required)

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/` | API info & version |
| `GET` | `/health` | Health check |
| `GET` | `/public/info` | Welcome message |
| `POST` | `/auth/signup` | Create new account |
| `POST` | `/auth/login` | Login & receive JWT |

### 🔒 Protected Routes (JWT Required)

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/protected/profile` | Get current user profile |
| `POST` | `/auth/logout` | Sign out current user |
| `GET` | `/tasks` | List all tasks |
| `GET` | `/tasks/{id}` | Get specific task |
| `POST` | `/tasks` | Create new task |
| `PUT` | `/tasks/{id}` | Update existing task |
| `DELETE` | `/task/{id}` | Delete specific task |
| `DELETE` | `/task` | Delete all tasks |

## Authentication Flow

### 1. Sign Up

```bash
curl -X POST "http://localhost:8000/auth/signup" \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "securepass123"}'
```

### 2. Login

```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "securepass123"}'
# Returns: JWT access token
```

### 3. Access Protected Routes

```bash
curl -X GET "http://localhost:8000/protected/profile" \
  -H "Authorization: Bearer <your-jwt-token>"
```

### Using Swagger UI

1. Click the **"Authorize"** button (top right)
2. Paste your JWT token (without "Bearer " prefix)
3. Click **"Authorize"** — all subsequent requests include the token automatically

## Project Structure

```javascript
flyrank_ai/
├── main.py              # FastAPI app, task routes, lifespan
├── auth.py              # Auth routes, JWT verification, Supabase client
├── connect_with_db.py   # Database models & CRUD operations
├── .env                 # Environment variables (not in git)
├── requirements.txt     # Python dependencies
└── README.md            # This file
```

## Architecture

```javascript
┌─────────────────┐     ┌──────────────────┐       ┌─────────────────┐
│   Client        │────▶│   FastAPI        │────▶  |    Supabase    │
│   (curl/Swagger)│     │   - auth.py      │       |   - Auth        │
└─────────────────┘     │   - main.py      |       |_________________|                 
                        |    - connect_    |       
                        |     with_db.py   │     
                        └──────────────────┘     
                                 │
                                 ▼
                        ┌──────────────────┐
                        │   SQLite DB      │
                        │   (tasks table)  │
                        └──────────────────┘
```

## Key Implementation Details

### JWT Verification

The `protected_profile` dependency extracts the Bearer token from the `Authorization` header and verifies it against Supabase:

```python
async def protected_profile(credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)]):
    token = credentials.credentials
    response = supabase.auth.get_user(token)  # Verify with Supabase
    if response:
        return {"id": response.user.id, "email": response.user.email, ...}
```

### Route Protection

Protected routers use FastAPI's `dependencies` parameter to enforce auth on all routes:

```python
app.include_router(protected_router, dependencies=[Depends(auth.protected_profile)])
app.include_router(db.router, dependencies=[Depends(auth.protected_profile)])
```

## Error Handling

| Status Code | Scenario |
| --- | --- |
| `400` | Missing/empty fields, weak password |
| `401` | Invalid credentials, missing/invalid JWT |
| `404` | Task not found |
| `409` | User already registered |
| `201` | Resource created successfully |

## Development

### Run Tests

```bash
# Test public route
curl -i http://localhost:8000/public/info

# Test protected route without token (should 401)
curl -i http://localhost:8000/protected/profile

# Test with token
curl -i -H "Authorization: Bearer <token>" http://localhost:8000/protected/profile
```

### Database Migrations

The database schema is auto-created on startup via the `lifespan` context manager in `main.py`.

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request
