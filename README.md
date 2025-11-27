# Coffee Machine Challenge

## About

A small FastAPI backend plus a Vue single-page app that simulates a connected coffee machine. The API keeps the machine state on disk (or in memory) and exposes endpoints to brew drinks, refill containers, and inspect the current levels. The Vue interface drives those endpoints and surfaces messages from the machine.

### Components

There are 4 components for building the app:

1. Docker - To containerize the app
2. API (Backend) - Using FastAPI
3. Frontend - Using Vue3
4. Simple JSON file for persistence (switchable to in-memory via env)

### Installation

1.  Clone the repository.
    `git clone https://github.com/angelonino38/coffee-machine-1.git`
2.  Go to project root directory
    `cd coffee-machine-1`

### Running with Docker

```bash
docker compose up --build
```

1. API is available at `http://localhost:8000/docs`
2. Frontend is served from Nginx at `http://localhost:4173`
3. Machine state lives inside `backend/data/machine_state.json` so it survives container restarts.

### Running in your local environment

Backend:

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Frontend:

```bash
cd frontend
npm install
npm run dev -- --host
```

Set `VITE_API_URL=http://localhost:8000` when running the UI dev server.

### Postman collection

Import `postman/CoffeeMachine.postman_collection.json` into Postman (or any compatible client). Set the `baseUrl` variable in the collection if your API runs somewhere other than `http://localhost:8000`.

### Tests

```bash
cd backend
pytest
```

### Assumptions

1. Default containers match the requirements (2L water, 500g coffee). Different capacities can be provided via env vars.
2. Brew recipes are fixed to espresso, double espresso, americano, and ristretto (the latter for future-proofing even though the UI does not expose it).
3. Fill endpoints accept milliliters for water and grams for coffee to keep forms simple.
4. State persistence uses a JSON file by default set `STATE_BACKEND=memory` to keep everything in RAM when desired.

_Note:_ The app's Docker compose configuration will use the following ports:

- **4173** - Frontend
- **8000** - API

If your environment is using the abovementioned ports, then adjust the port mapping defined in the docker-compose.yml file as desired.
