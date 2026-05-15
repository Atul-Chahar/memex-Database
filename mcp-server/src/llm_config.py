"""Model registry and pricing for multi-provider LLM routing."""

MODEL_REGISTRY = {
    "anthropic": {
        "haiku": {
            "name": "claude-haiku-4-20250514",
            "cost_input": 0.8,
            "cost_output": 4.0,
            "context_window": 200000,
        },
        "sonnet": {
            "name": "claude-sonnet-4-20250514",
            "cost_input": 3.0,
            "cost_output": 15.0,
            "context_window": 200000,
        },
        "opus": {
            "name": "claude-opus-4-20250514",
            "cost_input": 15.0,
            "cost_output": 75.0,
            "context_window": 200000,
        },
    },
    "openai": {
        "gpt4o-mini": {
            "name": "gpt-4o-mini",
            "cost_input": 0.15,
            "cost_output": 0.6,
            "context_window": 128000,
        },
        "gpt4o": {
            "name": "gpt-4o",
            "cost_input": 2.5,
            "cost_output": 10.0,
            "context_window": 128000,
        },
    },
    "ollama": {
        "llama3": {
            "name": "llama3.1:8b",
            "cost_input": 0.0,
            "cost_output": 0.0,
            "context_window": 128000,
        },
    },
}


def get_model_info(provider: str, model_key: str) -> dict | None:
    return MODEL_REGISTRY.get(provider, {}).get(model_key)


def calculate_cost(provider: str, model_key: str, input_tokens: int, output_tokens: int) -> float:
    info = get_model_info(provider, model_key)
    if not info:
        return 0.0
    return (input_tokens / 1000) * info["cost_input"] + (output_tokens / 1000) * info["cost_output"]


def list_all_models() -> list[dict]:
    result = []
    for provider, models in MODEL_REGISTRY.items():
        for key, info in models.items():
            result.append({
                "provider": provider,
                "key": key,
                "name": info["name"],
                "context_window": info["context_window"],
                "cost_input": info["cost_input"],
                "cost_output": info["cost_output"],
            })
    return result
