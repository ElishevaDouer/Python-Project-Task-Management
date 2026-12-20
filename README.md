# Project and Task Management System

A system for managing projects, tasks, users, and task review workflows. The project is being developed incrementally: user management is currently the only entity implemented end to end; the remaining modules, user interface, and reports are planned for future stages.

The full specification is available in [אפיון-מערכת.md](אפיון-מערכת.md). It describes the system requirements, target architecture, project structure, and implementation plan.

## Project Status

**Current Phase: Phase 2 - Authentication and Authorization**

Stage 1 established the stable user and database-session infrastructure. Stage 2 is now substantially implemented: users can log in and receive a JWT cookie, protected routes validate the token and expose the authenticated identity, and role-based authorization dependencies protect admin-only operations.

**Implemented**

- FastAPI-based API server.
- Controller, Service, and Repository layers for users.
- Pydantic schemas, SQLAlchemy models, and an SQLite database.
- A separate database session per API request, closed when the request completes.
- Password hashing with bcrypt.
- JWT login, logout, and authenticated-user endpoints.
- HttpOnly, SameSite=Strict access-token cookies.
- Authentication middleware for protected routes.
- Role-based authorization dependencies for admin, developer, and viewer roles.
- Authentication-middleware and role-authorization tests.
- Centralized handling of user errors: user not found, duplicate username, and attempts to delete a referenced user.
- Service, API, Repository, exception-handling, and session-lifecycle tests.

**Remaining in Stage 2**

- Password changes and resets are handled through the existing admin user-update endpoint; no separate endpoints are required.

**Planned**

- Complete project, task, comment, and task-history workflows.
- A React and TypeScript user interface in Hebrew with right-to-left layout.
- Search, filtering, basic reports, and Jupyter-based data analysis.

## Architecture

The server is designed as a layered modular monolith. Components run in a single FastAPI application and share an SQLite database:

```text
Browser: React + TypeScript
          │ HTTP / REST requests
          ▼
FastAPI: Controllers / Routers
          ▼
Services: business rules, authorization, and workflows
          ▼
Repositories: SQLAlchemy data access
          ▼
SQLite

Jupyter Notebook ── local read-only access ──► SQLite
```

Server dependency direction: **Controller → Service → Repository → Database**.

- **Controllers** receive HTTP requests and return responses and status codes.
- **Schemas** define request and response structures and validate data.
- **Services** implement business rules and workflows.
- **Repositories** read and write data using SQLAlchemy.
- **Models** represent business entities; **ORM** maps them to database tables.
- **Mappers** convert between API schemas, business entities, and ORM rows.
- **Database dependencies** provide a temporary session for each API request and close it when the request completes.

## Project Structure

```text
server/
├── main.py
├── Controllers/       # API routes
├── DB/                # Database connection and session dependencies
├── Exceptions/        # Centralized exception handlers
├── Models/            # Entities and enums
├── Repositories/      # ORM, interfaces, and data-access implementations
├── Schemas/           # Pydantic schemas
└── Services/          # Business logic and mappers

tests/                  # pytest tests using a temporary SQLite database
client/                 # React + TypeScript — planned
notebooks/              # Jupyter notebooks — planned
```

The `client/` and `notebooks/` directories are planned and have not yet been implemented. User and infrastructure tests are located under `tests/`.

## Technologies

- Python
- FastAPI and Uvicorn
- Pydantic
- SQLAlchemy
- SQLite
- bcrypt
- pytest and FastAPI TestClient
- React and TypeScript — planned
- Jupyter, Pandas, and NumPy — planned

## Local Installation and Development

Python and a virtual environment are required.

1. Create and activate a virtual environment on Windows:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Install the packages required by the server and tests:

   ```powershell
   python -m pip install fastapi uvicorn sqlalchemy bcrypt PyJWT pytest httpx python-dotenv
   ```

   The repository does not yet include a `requirements.txt` or `pyproject.toml`; a dependency manifest should be added later to manage and pin package versions.

   Copy `.env.example` to `.env` and set `JWT_SECRET_KEY` to a long, random secret. The local `.env` file is ignored by Git and must not be committed. Set `COOKIE_SECURE=true` when serving over HTTPS; keep it `false` for local HTTP development.

3. Optionally seed the initial administrator once:

   ```dotenv
   INITIAL_ADMIN_USERNAME=admin
   INITIAL_ADMIN_PASSWORD=replace-with-a-long-random-password
   INITIAL_ADMIN_NAME=System Administrator
   INITIAL_ADMIN_PHONE=
   ```

   Run:

   ```powershell
   python -m server.seed_admin
   ```

   The seed command creates the administrator only when the username does not exist. It does not replace or change an existing account.

4. From the repository root, start the server:

   ```powershell
   python -m uvicorn server.main:app --reload --host 127.0.0.1 --port 8000
   ```

5. Interactive FastAPI documentation is available at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

On startup, the server creates missing tables from the ORM models. The SQLite database file is located at `server/DB/library.db`. Each computer running the project has its own independent local data.

## Existing API Endpoints

The authentication endpoints currently connected to the application are:

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/auth/login` | Authenticate a user and set the access-token cookie |
| `POST` | `/auth/logout` | Clear the access-token cookie |
| `GET` | `/auth/me` | Return the authenticated user's profile |

The user endpoints currently connected to the application are:

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/user/get/{user_id}` | Retrieve a user by ID |
| `GET` | `/user/get_all` | Retrieve all users |
| `POST` | `/user/add` | Create a user |
| `PUT` | `/user/update/{user_id}` | Update a user and password |
| `DELETE` | `/user/delete/{user_id}` | Delete a user |

These are the current code paths. The implementation plan describes a gradual transition to consistent REST-style paths.

## Running Tests

Run from the repository root:

```powershell
python -m pytest -q tests
```

Tests use a temporary SQLite database and should not modify `server/DB/library.db`.

## Security and Environment Configuration

- Do not commit passwords, JWT keys, or other secrets.
- Store sensitive values in local environment configuration that is not shared.
- Store user passwords as hashes; never return them in API responses.
- JWTs are delivered through HttpOnly cookies and validated by authentication middleware.
- Protected operations additionally enforce role-based authorization in FastAPI dependencies.
- Initial-administrator seeding is implemented.
- Password changes and resets are performed only through the admin user-update flow.

## Implementation Roadmap

1. Stabilize and test the user and database-session infrastructure. **Completed**
2. Implement authentication, JWT, and authorization. **Completed**
3. Complete the project layers and workflows.
4. Complete tasks, review workflows, comments, and history.
5. Build a React client connected to the API.
6. Add Jupyter data analysis and perform end-to-end testing.

See the [full system specification](אפיון-מערכת.md) for entity definitions, permissions, task status transitions, acceptance criteria, and phase details.
