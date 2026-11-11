from enum import Enum 

class OpenAIEnum(Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"

class CohereEnum(Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"

class ProvidersEnum(Enum):
    OPENAI = "OpenAI"
    COHERE = "CoHere"
    GROQ = "groq"
    
