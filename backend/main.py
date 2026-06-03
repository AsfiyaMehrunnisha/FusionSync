from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

import importlib.util
from pathlib import Path

# Load the local `api/routes.py` module by file path to avoid import shadowing
routes_path = Path(__file__).parent / "api" / "routes.py"
spec = importlib.util.spec_from_file_location("local_api_routes", str(routes_path))
routes_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(routes_mod)
router = getattr(routes_mod, "router")

app = FastAPI(title="Oracle Fusion AI SQL Assistant")

# Enable CORS for the frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")

@app.get("/health")
def health_check():
    return {"status": "ok"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
