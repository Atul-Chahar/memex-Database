"""Tests for LLM router and model management."""

from unittest.mock import patch

from src.llm_config import calculate_cost, get_model_info, list_all_models
from src.llm_router import CallResult, LLMRouter


class TestModelRegistry:
    def test_get_model_info(self):
        info = get_model_info("anthropic", "haiku")
        assert info is not None
        assert info["name"] == "claude-haiku-4-20250514"

    def test_get_model_info_unknown(self):
        assert get_model_info("anthropic", "nonexistent") is None

    def test_calculate_cost(self):
        cost = calculate_cost("anthropic", "haiku", input_tokens=1000, output_tokens=500)
        assert cost == 2.8

    def test_list_all_models(self):
        models = list_all_models()
        assert len(models) >= 5
        providers = {m["provider"] for m in models}
        assert "anthropic" in providers
        assert "ollama" in providers


class TestLLMRouter:
    def test_init_with_defaults(self):
        config = {
            "llm_provider": "anthropic",
            "llm_model": "claude-sonnet-4-20250514",
            "llm_api_key": "test-key",
        }
        router = LLMRouter(config)
        assert router._operation_models["lint"] == "haiku"
        assert router._operation_models["query"] == "sonnet"

    def test_init_with_operation_overrides(self):
        config = {
            "llm_provider": "anthropic",
            "llm_model": "claude-sonnet-4-20250514",
            "llm_api_key": "test-key",
            "llm_operation_models": {"lint": "opus", "query": "haiku"},
        }
        router = LLMRouter(config)
        assert router._operation_models["lint"] == "opus"
        assert router._operation_models["query"] == "haiku"

    def test_switch_model(self):
        config = {
            "llm_provider": "anthropic",
            "llm_model": "claude-sonnet-4-20250514",
            "llm_api_key": "test",
        }
        router = LLMRouter(config)
        result = router.switch_model("lint", "opus")
        assert result["operation"] == "lint"
        assert result["model"] == "opus"
        assert router._operation_models["lint"] == "opus"

    @patch("src.llm_router.LLMRouter._call_anthropic")
    def test_call_with_mock(self, mock_call):
        mock_call.return_value = CallResult(
            content="Test response",
            model="claude-haiku-4-20250514",
            provider="anthropic",
            latency_ms=500.0,
            input_tokens=50,
            output_tokens=20,
            cost=0.1,
        )
        config = {
            "llm_provider": "anthropic",
            "llm_api_key": "test-key",
            "llm_operation_models": {"default": "haiku"},
        }
        router = LLMRouter(config)
        result = router.call("default", "Hello")
        assert result.content == "Test response"
        assert result.provider == "anthropic"

    def test_get_status(self):
        config = {
            "llm_provider": "anthropic",
            "llm_model": "claude-sonnet-4-20250514",
            "llm_api_key": "test-key",
        }
        router = LLMRouter(config)
        status = router.get_status()
        assert "providers" in status
        assert "operation_models" in status
        assert "total_cost" in status

    def test_get_model_config(self):
        config = {"llm_provider": "anthropic", "llm_api_key": "test"}
        router = LLMRouter(config)
        cfg = router._get_model_config("haiku", "anthropic")
        assert cfg is not None
        assert cfg.name == "claude-haiku-4-20250514"

    def test_get_provider_for_model_key(self):
        config = {"llm_provider": "anthropic", "llm_api_key": "test"}
        router = LLMRouter(config)
        assert router._get_provider_for_model_key("haiku") == "anthropic"
        assert router._get_provider_for_model_key("gpt4o-mini") == "openai"
        assert router._get_provider_for_model_key("llama3") == "ollama"

    def test_reload_config(self):
        config = {
            "llm_provider": "anthropic",
            "llm_api_key": "test",
            "llm_operation_models": {"lint": "haiku"},
        }
        router = LLMRouter(config)
        assert router._operation_models["lint"] == "haiku"

        new_config = {
            "llm_provider": "anthropic",
            "llm_api_key": "test",
            "llm_operation_models": {"lint": "opus"},
        }
        router.reload_config(new_config)
        assert router._operation_models["lint"] == "opus"
