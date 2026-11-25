from enum import Enum,auto


class OpenAIEnum(Enum):
    def _generate_next_value_(name, start, count, last_values):
        return name.lower()
    USER = auto()
    ASSISTANT = auto()
    SYSTEM = auto()

class CohereEnum(Enum):
    def _generate_next_value_(name, start, count, last_values):
        return name.lower()
    USER = auto()
    ASSISTANT = auto()
    SYSTEM = auto()

class EmbeddingTypeEnum(Enum):
    def _generate_next_value_(name, start, count, last_values):
        return name.lower()
    SEARCH_DOCUMENT = auto()
    SEARCH_QUERY = auto()

class ProvidersEnum(Enum):
    def _generate_next_value_(name, start, count, last_values):
        return name.lower()
    OPENAI = auto()
    COHERE = auto()
    GROQ = auto()
    OLLAMA = auto()
    
class LanguageEnum(Enum):
    def _generate_next_value_(name, start, count, last_values):
        return name.lower()
    AR = auto()
    EN = auto()