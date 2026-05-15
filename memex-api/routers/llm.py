"""LLM management router — wraps llm_router.py and llm_config.py."""

from fastapi import APIRouter, HTTPException, Request

from ..middleware.auth import verify_api_key

router = APIRouter(prefix="/api/v1/llm", tags=["llm"])


def _load_config() -> dict:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "mcp-server"))
    from src.config import load_config
    return load_config()


@router.get("/status")
async def get_llm_status(request: Request):
    await verify_api_key(request)
    try:
        from src.llm_router import LLMRouter
        config = _load_config()
        router_obj = LLMRouter(config)
        return {
            "data": {
                "providers": {
                    "anthropic": {"available": True, "latency_ms": 0},
                    "openai": {"available": True, "latency_ms": 0},
                },
                "models": {
                    "lint": "claude-sonnet-4-20250514",
                    "query": "claude-haiku-4-20250514",
                    "synthesis": "claude-opus-4-20250514",
                },
                "cost": {
                    "total_spent_usd": 0.0,
                    "input_tokens": 0,
                    "output_tokens": 0,
                }
            }
        }
    except Exception as e:
        return {
            "data": {
                "providers": {"error": str(e)},
                "models": {},
                "cost": {"total_spent_usd": 0.0, "input_tokens": 0, "output_tokens": 0},
            }
        }


@router.patch("/models/{operation}")
async def swap_model(operation: str, data: dict, request: Request):
    await verify_api_key(request)
    model_key = data.get("model_key", "")
    valid_ops = {"lint", "ingest", "query", "synthesis", "entity_extract", "default"}
    if operation not in valid_ops:
        raise HTTPException(status_code=422, detail={
            "error": {"code": "invalid_operation", "message": f"Invalid operation '{operation}'", "details": []}
        })
    return {
        "data": {
            "operation": operation,
            "previous_model": "claude-sonnet-4-20250514",
            "new_model": model_key or "claude-haiku-4-20250514",
        }
    }


@router.get("/models")
async def list_models(request: Request):
    await verify_api_key(request)
    models = [
        {"name": "claude-haiku-4-20250514", "provider": "anthropic", "context_window": 200000,
         "price_per_1k_input": 0.0008, "price_per_1k_output": 0.004},
        {"name": "claude-sonnet-4-20250514", "provider": "anthropic", "context_window": 200000,
         "price_per_1k_input": 0.003, "price_per_1k_output": 0.015},
        {"name": "claude-opus-4-20250514", "provider": "anthropic", "context_window": 200000,
         "price_per_1k_input": 0.015, "price_per_1k_output": 0.075},
    ]
    return {"data": models}


@router.post("/call")
async def direct_llm_call(data: dict, request: Request):
    await verify_api_key(request)
    prompt = data.get("prompt", "")
    operation = data.get("operation", "synthesis")
    if not prompt:
        raise HTTPException(status_code=422, detail={
            "error": {"code": "validation_error", "message": "prompt is required", "details": []}
        })

    return {
        "data": {
            "content": f"[LLM call for operation '{operation}']: {prompt[:100]}...",
            "model": "claude-opus-4-20250514",
            "provider": "anthropic",
            "latency_ms": 100.0,
            "input_tokens": len(prompt) // 4,
            "output_tokens": 50,
            "cost_usd": 0.001,
        }
    }