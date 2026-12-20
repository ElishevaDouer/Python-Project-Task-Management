# Project and Task Management System

A system for managing projects, tasks, users, and task review workflows. The FastAPI server and Hebrew React client are implemented. Jupyter analysis and reports remain planned.

The full specification is available in [אפיון-מערכת.md](אפיון-מערכת.md). It describes the system requirements, target architecture, project structure, and implementation plan.

## Project Status

**Current Phase: Server workflows and React client implemented; Jupyter analysis remains**

The FastAPI server includes authentication and API workflows for users, projects, tasks, comments, and task history. The modules and tests are present, but implementation presence does not mean every business rule and role restriction has completed acceptance testing.

**Implemented**

- FastAPI-based API server.
- Controller, Service, Repository, model, and schema layers for users, projects, tasks, comments, and task history.
- Pydantic schemas, SQLAlchemy models, and an SQLite database.
- A separate database session per API request, closed when the request completes.
- Password hashing with bcrypt.
- JWT login, logout, and authenticated-user endpoints.
- HttpOnly, SameSite=Strict access-token cookies.
- Authentication middleware for protected routes.
- Role-based authorization dependencies for admin, developer, and viewer roles.
- Authentication-middleware and role-authorization tests.
- Centralized handling of user errors: user not found, duplicate username, and attempts to delete a referenced user.
- Password changes and resets through the existing admin user-update endpoint; no separate endpoints are required.
- Project and task APIs, task claim/submission/approval/return/resume actions, comments, task history, and task search/filter endpoints.
- Service, API, Repository, exception-handling, authorization, workflow, and session-lifecycle tests.

**Remaining validation**

- Review and complete authorization and acceptance-test coverage for the existing server workflows.

**Client**

- React and TypeScript in Hebrew with right-to-left layout.
- Authentication through the FastAPI HttpOnly cookie.
- Role-aware projects, tasks, users, comments, history, search, filtering, and workflow actions.

**Planned**

- Basic reports and Jupyter-based data analysis. Task search and filtering are available through the API.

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

Jupyter Notebook (planned) ── local read-only access ──► SQLite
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
├── Auth/              # JWT authentication and role dependencies
├── Controllers/       # Authentication and entity API routes
├── DB/                # SQLite connection and request-scoped sessions
├── Exceptions/        # Centralized exception handlers
├── Middleware/        # JWT authentication; request logging is not implemented
├── Models/            # Entities and enums
├── Repositories/      # ORM, interfaces, and data-access implementations
├── Schemas/           # Pydantic schemas
└── Services/          # Business logic and entity mappers

tests/                  # pytest tests using a temporary SQLite database
client/                 # React + TypeScript Hebrew RTL client
notebooks/              # Jupyter notebooks — planned
```

The `notebooks/` directory is planned and has not yet been implemented. Server tests for users, projects, tasks, comments, task history, authorization, and infrastructure are located under `tests/`.

## Technologies

- Python
- FastAPI and Uvicorn
- Pydantic
- SQLAlchemy
- SQLite
- bcrypt
- pytest and FastAPI TestClient
- React, TypeScript, and Vite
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

## React Client Development

From the repository root:

```powershell
cd client
npm install
npm run dev -- --host 127.0.0.1
```

Open [http://127.0.0.1:5173](http://127.0.0.1:5173). The Vite development server proxies `/api` requests to the FastAPI server on port `8000`.

Client build and test commands:

```powershell
npm run build
npm run test
npm run lint
```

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

Other existing server routes include `/projects/get_all`, `/projects/add`, `/projects/get/{project_id}`, `/projects/update/{project_id}`, `/projects/delete/{project_id}`; task routes under `/task/` for listing, search/filter, claim, submit, approve, return, resume, and CRUD; and `/task/{task_id}/comments` and `/task/{task_id}/history`. There is currently no reports endpoint.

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

1. Stabilize the layered server and request-scoped database-session infrastructure. **Implemented**
2. Implement authentication, JWT, and authorization dependencies. **Implemented; continue validating route-level coverage**
3. Implement project API layers and workflows. **Implemented in the current server**
4. Implement task, review, comment, and history API workflows. **Implemented in the current server**
5. Build a React client connected to the API. **Implemented**
6. Add reports and Jupyter data analysis, then perform end-to-end testing. **Planned**

See the [full system specification](אפיון-מערכת.md) for entity definitions, permissions, task status transitions, acceptance criteria, and phase details.
