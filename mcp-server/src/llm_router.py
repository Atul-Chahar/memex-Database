"""Unified LLM client with per-operation routing and provider hot-swap."""

import logging
import time
from dataclasses import dataclass
from typing import Literal, Optional

logger = logging.getLogger("memex")


@dataclass
class ModelConfig:
    name: str
    provider: Literal["anthropic", "openai", "ollama"]
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    max_tokens: int = 4096
    cost_per_1k_input: float = 0.0
    cost_per_1k_output: float = 0.0


@dataclass
class CallResult:
    content: str
    model: str
    provider: str
    latency_ms: float
    input_tokens: int = 0
    output_tokens: int = 0
    cost: float = 0.0


class LLMRouter:
    DEFAULT_MODELS = {
        "anthropic": {
            "sonnet": ModelConfig(
                name="claude-sonnet-4-20250514",
                provider="anthropic",
                cost_per_1k_input=3.0,
                cost_per_1k_output=15.0,
            ),
            "haiku": ModelConfig(
                name="claude-haiku-4-20250514",
                provider="anthropic",
                cost_per_1k_input=0.8,
                cost_per_1k_output=4.0,
            ),
            "opus": ModelConfig(
                name="claude-opus-4-20250514",
                provider="anthropic",
                cost_per_1k_input=15.0,
                cost_per_1k_output=75.0,
            ),
        },
        "openai": {
            "gpt4o": ModelConfig(
                name="gpt-4o",
                provider="openai",
                cost_per_1k_input=2.5,
                cost_per_1k_output=10.0,
            ),
            "gpt4o-mini": ModelConfig(
                name="gpt-4o-mini",
                provider="openai",
                cost_per_1k_input=0.15,
                cost_per_1k_output=0.6,
            ),
        },
        "ollama": {
            "llama3": ModelConfig(
                name="llama3.1:8b",
                provider="ollama",
                base_url="http://localhost:11434/v1",
                cost_per_1k_input=0.0,
                cost_per_1k_output=0.0,
            ),
        },
    }

    OPERATION_DEFAULT = {
        "lint": "haiku",
        "ingest": "sonnet",
        "query": "sonnet",
        "synthesis": "opus",
        "entity_extract": "haiku",
        "default": "sonnet",
    }

    def __init__(self, config: dict):
        self.config = config
        self._provider_cache: dict[str, object] = {}
        self._cost_total: float = 0.0
        self._calls_by_operation: dict[str, int] = {}
        self._operation_models: dict[str, str] = {}
        self._config_hash: str = ""
        self._load_config()

    def _load_config(self):
        op_models = self.config.get("llm_operation_models", {})
        self._operation_models = {**self.OPERATION_DEFAULT, **op_models}

    def _get_model_config(self, model_key: str, provider: str) -> Optional[ModelConfig]:
        provider_models = self.DEFAULT_MODELS.get(provider, {})
        return provider_models.get(model_key)

    def _get_provider_for_model_key(self, model_key: str) -> str:
        for provider, models in self.DEFAULT_MODELS.items():
            if model_key in models:
                return provider
        return self.config.get("llm_provider", "anthropic")

    def _call_anthropic(
        self,
        prompt: str,
        model: str,
        system: Optional[str] = None,
        max_tokens: int = 4096,
    ) -> CallResult:
        from anthropic import Anthropic

        api_key = self.config.get("llm_api_key")
        if not api_key:
            raise ValueError("llm_api_key not configured for Anthropic provider")

        client = Anthropic(api_key=api_key)
        start = time.perf_counter()

        extra_kwargs = {}
        if system:
            extra_kwargs["system"] = system

        try:
            response = client.messages.create(
                model=model,
                max_tokens=max_tokens,
                messages=[{"role": "user", "content": prompt}],
                **extra_kwargs,
            )
            latency_ms = (time.perf_counter() - start) * 1000

            input_tokens = response.usage.input_tokens
            output_tokens = response.usage.output_tokens

            model_info = self._get_model_config(
                self._model_key_for_provider_model(provider="anthropic", model=model),
                "anthropic",
            )
            if model_info is None:
                model_info = ModelConfig(name=model, provider="anthropic")
            cost = (input_tokens / 1000) * model_info.cost_per_1k_input + (
                output_tokens / 1000
            ) * model_info.cost_per_1k_output

            return CallResult(
                content=response.content[0].text,
                model=model,
                provider="anthropic",
                latency_ms=latency_ms,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                cost=cost,
            )
        except Exception as e:
            logger.error(f"Anthropic API call failed: {e}")
            raise

    def _call_openai(
        self,
        prompt: str,
        model: str,
        system: Optional[str] = None,
        max_tokens: int = 4096,
    ) -> CallResult:
        from openai import OpenAI

        api_key = self.config.get("llm_api_key")
        if not api_key:
            raise ValueError("llm_api_key not configured for OpenAI provider")

        base_url = self.config.get("ollama_host", "https://api.openai.com/v1")
        client = OpenAI(api_key=api_key, base_url=base_url)
        start = time.perf_counter()

        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        try:
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                max_tokens=max_tokens,
            )
            latency_ms = (time.perf_counter() - start) * 1000

            input_tokens = response.usage.prompt_tokens
            output_tokens = response.usage.completion_tokens

            model_key = self._model_key_for_provider_model(provider="openai", model=model)
            model_info = self._get_model_config(model_key, "openai")
            if model_info is None:
                model_info = ModelConfig(name=model, provider="openai")
            cost = (input_tokens / 1000) * model_info.cost_per_1k_input + (
                output_tokens / 1000
            ) * model_info.cost_per_1k_output

            return CallResult(
                content=response.choices[0].message.content or "",
                model=model,
                provider="openai",
                latency_ms=latency_ms,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                cost=cost,
            )
        except Exception as e:
            logger.error(f"OpenAI API call failed: {e}")
            raise

    def _call_ollama(
        self,
        prompt: str,
        model: str,
        system: Optional[str] = None,
        max_tokens: int = 4096,
    ) -> CallResult:
        from openai import OpenAI

        base_url = self.config.get("ollama_host", "http://localhost:11434/v1")
        api_key = self.config.get("ollama_api_key", "ollama")
        client = OpenAI(api_key=api_key, base_url=base_url)
        start = time.perf_counter()

        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        try:
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                max_tokens=max_tokens,
            )
            latency_ms = (time.perf_counter() - start) * 1000

            input_tokens = response.usage.prompt_tokens if response.usage else 0
            output_tokens = response.usage.completion_tokens if response.usage else 0

            if not input_tokens and not output_tokens:
                input_tokens = len(prompt) // 4
                output_tokens = len(response.choices[0].message.content or "") // 4

            cost = 0.0

            return CallResult(
                content=response.choices[0].message.content or "",
                model=model,
                provider="ollama",
                latency_ms=latency_ms,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                cost=cost,
            )
        except Exception as e:
            logger.error(f"Ollama API call failed: {e}")
            raise

    def _model_key_for_provider_model(self, provider: str, model: str) -> str:
        for key, cfg in self.DEFAULT_MODELS.get(provider, {}).items():
            if cfg.name == model:
                return key
        fallback = {"anthropic": "sonnet", "openai": "gpt4o", "ollama": "llama3"}
        return fallback.get(provider, "sonnet")

    def call(
        self,
        operation: str,
        prompt: str,
        system: Optional[str] = None,
        max_tokens: Optional[int] = None,
    ) -> CallResult:
        model_key = self._operation_models.get(operation, "default")
        provider = self._get_provider_for_model_key(model_key)

        model_cfg = self._get_model_config(model_key, provider)
        if model_cfg is None:
            raise ValueError(f"No model config for {provider}/{model_key}")

        model = model_cfg.name
        max_tokens = max_tokens or model_cfg.max_tokens

        self._calls_by_operation[operation] = self._calls_by_operation.get(operation, 0) + 1

        if provider == "anthropic":
            result = self._call_anthropic(prompt, model, system=system, max_tokens=max_tokens)
        elif provider == "openai":
            result = self._call_openai(prompt, model, system=system, max_tokens=max_tokens)
        elif provider == "ollama":
            result = self._call_ollama(prompt, model, system=system, max_tokens=max_tokens)
        else:
            raise ValueError(f"Unknown provider: {provider}")

        self._cost_total += result.cost
        return result

    def health_check(self, provider: str) -> dict:
        start = time.perf_counter()
        available = False
        models: list[str] = []
        error_msg = ""

        try:
            if provider == "anthropic":
                from anthropic import Anthropic
                api_key = self.config.get("llm_api_key", "")
                if api_key:
                    client = Anthropic(api_key=api_key)
                    client.messages.create(
                        model="claude-haiku-4-20250514",
                        max_tokens=1,
                        messages=[{"role": "user", "content": "hi"}],
                    )
                    available = True
                    models = [cfg.name for cfg in self.DEFAULT_MODELS["anthropic"].values()]
            elif provider == "openai":
                from openai import OpenAI
                api_key = self.config.get("llm_api_key", "")
                base_url = self.config.get("ollama_host", "https://api.openai.com/v1")
                if api_key:
                    client = OpenAI(api_key=api_key, base_url=base_url)
                    client.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=[{"role": "user", "content": "hi"}],
                        max_tokens=1,
                    )
                    available = True
                    models = [cfg.name for cfg in self.DEFAULT_MODELS["openai"].values()]
            elif provider == "ollama":
                from openai import OpenAI
                base_url = self.config.get("ollama_host", "http://localhost:11434/v1")
                api_key = self.config.get("ollama_api_key", "ollama")
                client = OpenAI(api_key=api_key, base_url=base_url)
                client.chat.completions.create(
                    model="llama3.1:8b",
                    messages=[{"role": "user", "content": "hi"}],
                    max_tokens=1,
                )
                available = True
                models = [cfg.name for cfg in self.DEFAULT_MODELS["ollama"].values()]
        except Exception as e:
            error_msg = str(e)

        latency_ms = (time.perf_counter() - start) * 1000
        return {
            "provider": provider,
            "available": available,
            "latency_ms": round(latency_ms, 1),
            "models": models,
            "error": error_msg if error_msg else None,
        }

    def get_status(self) -> dict:
        return {
            "providers": {
                p: self.health_check(p) for p in ["anthropic", "openai", "ollama"]
            },
            "operation_models": self._operation_models,
            "total_cost": round(self._cost_total, 6),
            "calls_by_operation": dict(self._calls_by_operation),
        }

    def switch_model(self, operation: str, model_key: str) -> dict:
        self._operation_models[operation] = model_key
        return {"operation": operation, "model": model_key}

    def reload_config(self, config: dict):
        self.config = config
        self._load_config()
        self._provider_cache.clear()
