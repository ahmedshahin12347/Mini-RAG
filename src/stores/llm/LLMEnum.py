from enum import Enum 

class OpenAIEnum(Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"

class CohereEnum(Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"

    SEARCH_DOCUMENT = "search_document"
    SEARCH_QUERY = "search_query"

class ProvidersEnum(Enum):
    OPENAI = "OpenAI"
    COHERE = "CoHere"
    GROQ = "Groq"
    
