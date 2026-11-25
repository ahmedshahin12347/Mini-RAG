from .InterfaceLLM import InterfaceLLM
from .providers.OpenAiProvider import OpenAiProvider
from .providers.CohereProvider import CohereProvider
from .LLMEnum import ProvidersEnum

class LLMFactory:

    _providers = {
        ProvidersEnum.OPENAI.value: OpenAiProvider,
        ProvidersEnum.COHERE.value: CohereProvider,
        ProvidersEnum.GROQ.value:   OpenAiProvider,
        ProvidersEnum.OLLAMA.value:OpenAiProvider,
    }

    _supports_base_url = {
        ProvidersEnum.OPENAI.value,
        ProvidersEnum.GROQ.value,
        ProvidersEnum.OLLAMA.value,
    }

    @classmethod
    def _build(cls, provider_name, base_kwargs, base_url=None) -> InterfaceLLM:
        provider_cls = cls._providers.get(provider_name)
        if provider_cls is None:
            raise ValueError(
                f"Unknown provider '{provider_name}'. "
                f"Available: {list(cls._providers.keys())}"
            )
        kwargs = {**base_kwargs}
        if provider_name in cls._supports_base_url:
            kwargs["base_url"] = base_url
        return provider_cls(**kwargs)

    @classmethod
    def create_generation_provider(cls, config) -> InterfaceLLM:
        return cls._build(
            config.LLM_GENERATION_PROVIDER,
            {
                "api_key": config.LLM_GENERATION_API_KEY,
                "generation_model": config.LLM_GENERATION_MODEL,
            },
            base_url=config.LLM_GENERATION_BASE_URL,
        )

    @classmethod
    def create_embedding_provider(cls, config) -> InterfaceLLM:
        return cls._build(
            config.LLM_EMBEDDING_PROVIDER,
            {
                "api_key": config.LLM_EMBEDDING_API_KEY,
                "embedding_model": config.LLM_EMBEDDING_MODEL,
                "max_input_size": config.LLM_MAX_INPUT_SIZE,
            },
            base_url=config.LLM_EMBEDDING_BASE_URL,
        )