import os
from pathlib import Path
from fastapi import APIRouter
from pydantic import BaseModel
from ai.orchestrator import process_prompt, AIGeneratedResponse
from ai.template_generator import generate_template, TemplateResponse
from metadata.repository import get_all_tables, get_table_details
from database.fusion_connection import (
    execute_query, get_table_data,
    test_connection, test_connection_with_credentials,
)

router = APIRouter()

# ── Request models ────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    prompt: str

class ExecuteRequest(BaseModel):
    sql: str

class TemplateRequest(BaseModel):
    xml_data: str
    description: str
    template_type: str

class FusionCreds(BaseModel):
    url: str
    username: str
    password: str
    verify_ssl: bool = True

# ── Chat & SQL ────────────────────────────────────────────────────────────────

@router.post("/chat", response_model=AIGeneratedResponse)
def chat_endpoint(request: ChatRequest):
    return process_prompt(request.prompt)

@router.post("/execute")
def execute_endpoint(request: ExecuteRequest):
    return execute_query(request.sql)

# ── Template ──────────────────────────────────────────────────────────────────

@router.post("/template/generate", response_model=TemplateResponse)
def generate_template_endpoint(request: TemplateRequest):
    return generate_template(request.xml_data, request.description, request.template_type)

# ── Metadata ──────────────────────────────────────────────────────────────────

@router.get("/metadata/tables")
def get_tables_endpoint():
    return get_all_tables()

@router.get("/metadata/tables/{table_name}")
def get_table_details_endpoint(table_name: str):
    return get_table_details(table_name)

# ── Fusion live data ──────────────────────────────────────────────────────────

@router.get("/fusion/table/{table_name}")
def fusion_table_data(table_name: str, limit: int = 100):
    """Fetch live data for a named Fusion table — used by the table-tab switcher."""
    return get_table_data(table_name, limit=limit)

# ── Fusion connection test ────────────────────────────────────────────────────

@router.get("/fusion/test")
def fusion_test():
    """Test connection using credentials currently loaded in the backend process."""
    return test_connection()

@router.post("/fusion/test-credentials")
def fusion_test_credentials(req: FusionCreds):
    """Test connection with supplied credentials (does not persist them)."""
    return test_connection_with_credentials(req.url, req.username, req.password, req.verify_ssl)

# ── Fusion credentials save ───────────────────────────────────────────────────

def _find_env_path() -> Path:
    """Locate the backend .env file regardless of cwd."""
    # Try relative to this file first (backend/api/routes.py → backend/.env)
    candidate = Path(__file__).parent.parent / ".env"
    if candidate.exists():
        return candidate
    # Fallback: walk up from cwd
    for p in [Path.cwd(), Path.cwd().parent]:
        c = p / "backend" / ".env"
        if c.exists():
            return c
        c2 = p / ".env"
        if c2.exists():
            return c2
    # Last resort: create next to this file
    return Path(__file__).parent.parent / ".env"


@router.post("/fusion/save")
def fusion_save(req: FusionCreds):
    """
    Persist Fusion credentials to backend/.env and hot-reload them
    into the running process so the test endpoint uses the new values.
    """
    try:
        env_path = _find_env_path()

        # Read existing file (preserve GROQ_API_KEY, LLM_MODEL, etc.)
        existing_lines = env_path.read_text(encoding="utf-8").splitlines() if env_path.exists() else []

        updates = {
            "FUSION_URL":        req.url.rstrip("/"),
            "FUSION_USERNAME":   req.username,
            "FUSION_PASSWORD":   req.password,
            "FUSION_VERIFY_SSL": str(req.verify_ssl).lower(),
        }

        new_lines = []
        updated   = set()
        for line in existing_lines:
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                new_lines.append(line)
                continue
            key = line.split("=", 1)[0].strip()
            if key in updates:
                new_lines.append(f'{key}="{updates[key]}"')
                updated.add(key)
            else:
                new_lines.append(line)

        # Append any keys not already in file
        for key, val in updates.items():
            if key not in updated:
                new_lines.append(f'{key}="{val}"')

        env_path.write_text("\n".join(new_lines) + "\n", encoding="utf-8")

        # ── Hot-reload into the running process ──────────────────────────────
        for key, val in updates.items():
            os.environ[key] = val

        # Also reload the fusion_connection module globals so test_connection works
        import database.fusion_connection as fc
        fc.FUSION_URL      = os.environ.get("FUSION_URL", "").rstrip("/")
        fc.FUSION_USERNAME = os.environ.get("FUSION_USERNAME", "")
        fc.FUSION_PASSWORD = os.environ.get("FUSION_PASSWORD", "")
        fc.FSCM_BASE       = f"{fc.FUSION_URL}/fscmRestApi/resources/{fc.FUSION_REST_VER}"
        fc.HCM_BASE        = f"{fc.FUSION_URL}/hcmRestApi/resources/{fc.FUSION_REST_VER}"

        return {"saved": True, "path": str(env_path)}

    except Exception as e:
        return {"saved": False, "error": str(e)}
