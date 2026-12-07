# MAIMS

## Run the application

1. Copy `.env.example` to `.env` and set a local PostgreSQL password.
2. Start the database, API, and React frontend:

   ```sh
   docker compose up --build
   ```

3. Open the dashboard at <http://localhost:3000>. API docs are available at
   <http://localhost:3000/docs>.

The dashboard reads and writes through the FastAPI REST API. It supports
product/category/supplier/warehouse creation, inventory and movement history,
and stock receipts, dispatches, transfers, and adjustments.

## Frontend development without Docker

```sh
cd frontend
npm install
npm run dev
```

The Vite development server proxies API requests to `http://localhost:8000`.
Start PostgreSQL and the backend separately before using database-backed views.
