from .InterfaceLLM import InterfaceLLM
from .providers.OpenAiProvider import OpenAiProvider
from .providers.CohereProvider import CohereProvider
from .LLMEnum import ProvidersEnum


class LLMFactory:
    _providers = {
        ProvidersEnum.OPENAI.value: OpenAiProvider,
        ProvidersEnum.COHERE.value: CohereProvider,
        ProvidersEnum.GROQ.value: OpenAiProvider
    }

    _extra_params = {
        ProvidersEnum.OPENAI.value: {"base_url": "BASE_URL"},
        ProvidersEnum.COHERE.value: {},
        ProvidersEnum.GROQ.value: {"base_url": "BASE_URL"}
    }

    @classmethod
    def create(cls, config) -> InterfaceLLM:
        name = config.LLM_PROVIDER
        provider_cls = cls._providers.get(name)

        if provider_cls is None:
            raise ValueError(
                f"Unknown provider '{name}'. "
                f"Available: {list(cls._providers.keys())}"
            )

        kwargs = {
            "api_key": config.LLM_API_KEY,
            "generation_model": config.GENERATION_MODEL,
            "embedding_model": config.EMBEDDING_MODEL,
            "max_input_size": config.MAX_INPUT_SIZE,
        }

        for param_name, config_field in cls._extra_params[name].items():
            kwargs[param_name] = getattr(config, config_field)

        return provider_cls(**kwargs)