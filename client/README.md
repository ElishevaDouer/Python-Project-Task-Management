# React Client

The Hebrew, right-to-left React client for the project and task management system.

## Requirements

- Node.js
- npm
- A running FastAPI server on `http://127.0.0.1:8000`

## Run Locally

```powershell
cd client
npm install
npm run dev -- --host 127.0.0.1
```

Open `http://127.0.0.1:5173/`.

Vite proxies `/api` to `http://127.0.0.1:8000` and forwards cookies through the proxy. During local development, keep both services on `localhost` or `127.0.0.1`; do not mix hostnames.

## Commands

```powershell
npm run build
npm run test
npm run lint
```

The repository-level `.gitignore` is the only ignore configuration for the project. It excludes `client/node_modules`, build output, logs, and local environment files.
