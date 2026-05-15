"""Quality and lint router — wraps quality_gate.py and health_score.py."""

from fastapi import APIRouter, HTTPException, Request

from ..middleware.auth import verify_api_key

router = APIRouter(prefix="/api/v1", tags=["quality"])


def _load_config() -> dict:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "mcp-server"))
    from src.config import load_config
    return load_config()


@router.get("/quality/score")
async def get_quality_score(request: Request):
    await verify_api_key(request)
    config = _load_config()
    from src.health_score import HealthScore
    hs = HealthScore(config["wiki_path"])
    score_data = hs.calculate()
    return {
        "data": {
            "score": score_data.get("score", 0),
            "grade": score_data.get("grade", "F"),
            "components": score_data.get("components", {}),
            "total_pages": score_data.get("total_pages", 0),
            "calculated_at": score_data.get("calculated_at", ""),
        }
    }


@router.post("/quality/check")
async def check_quality(content: str, request: Request):
    await verify_api_key(request)
    config = _load_config()
    from src.quality_gate import QualityGate
    qg = QualityGate(config["wiki_path"])
    result = qg.check(content)

    errors = []
    warnings = []
    if not result.get("frontmatter_valid", True):
        errors.append({"field": "frontmatter", "code": "MISSING_REQUIRED", "message": "Missing required frontmatter fields"})
    if not result.get("has_body", True):
        errors.append({"field": "body", "code": "MISSING", "message": "Page body is empty"})

    score = result.get("score", 100)
    passed = score >= 70 and len(errors) == 0

    return {
        "data": {
            "passed": passed,
            "score": score,
            "issues": errors,
            "warnings": warnings,
        }
    }


@router.get("/lint")
async def run_lint(request: Request):
    await verify_api_key(request)
    config = _load_config()
    from src.wiki import Wiki
    from src.lint_tools import run_wiki_lint
    wiki = Wiki(config["wiki_path"])
    result = run_wiki_lint(wiki)
    return {"data": result}


@router.get("/lint/links")
async def check_links(request: Request):
    await verify_api_key(request)
    config = _load_config()
    from src.lint_tools import check_broken_links
    result = check_broken_links(config["wiki_path"])
    return {"data": result}