"""MCP tools for LLM management and routing."""

import json

from ..llm_config import list_all_models
from ..llm_router import LLMRouter

_router: LLMRouter | None = None


def _get_router(config: dict) -> LLMRouter:
    global _router
    if _router is None:
        _router = LLMRouter(config)
    return _router


def register_llm_tools(mcp):
    config = mcp.config
    router = _get_router(config)

    @mcp.tool()
    def get_llm_status() -> str:
        """Get status of all LLM providers, configured models, and cost tracking.

        Returns provider availability, latency, per-operation model assignments,
        and cumulative cost stats.
        """
        status = router.get_status()
        return json.dumps(status, indent=2)

    @mcp.tool()
    def switch_llm_model(operation: str, model_key: str) -> str:
        """Hot-swap the model used for a specific operation.

        Changes take effect immediately for subsequent calls.
        Does not persist across server restarts (update config for permanence).

        Args:
            operation: Operation to retarget: lint, ingest, query, synthesis,
                entity_extract, default
            model_key: Model to use: haiku, sonnet, opus, gpt4o, gpt4o-mini, llama3
        """
        valid_ops = {"lint", "ingest", "query", "synthesis", "entity_extract", "default"}
        valid_models = {"haiku", "sonnet", "opus", "gpt4o", "gpt4o-mini", "llama3"}
        if operation not in valid_ops:
            return json.dumps({"error": f"Invalid operation. Must be one of: {valid_ops}"})
        if model_key not in valid_models:
            return json.dumps({"error": f"Invalid model_key. Must be one of: {valid_models}"})
        result = router.switch_model(operation, model_key)
        return json.dumps(result, indent=2)

    @mcp.tool()
    def list_available_models() -> str:
        """List all available models across all configured providers.

        Returns model name, provider, context window size, and pricing per 1K tokens.
        """
        models = list_all_models()
        return json.dumps(models, indent=2)

    @mcp.tool()
    def call_llm(operation: str, prompt: str, system: str = "") -> str:
        """Call the LLM router directly for a given operation.

        Use this for custom LLM calls that need specific model routing.
        Automatically routes to the configured model for the operation.

        Args:
            operation: Operation type (determines model): lint, ingest, query,
                synthesis, entity_extract, default
            prompt: The user prompt to send
            system: Optional system prompt
        """
        try:
            result = router.call(
                operation, prompt, system=system if system else None
            )
            return json.dumps({
                "content": result.content,
                "model": result.model,
                "provider": result.provider,
                "latency_ms": round(result.latency_ms, 1),
                "input_tokens": result.input_tokens,
                "output_tokens": result.output_tokens,
                "cost": round(result.cost, 6),
            }, indent=2)
        except Exception as e:
            return json.dumps({"error": str(e)})
