from string import Template
from ..base_language import BaseLanguage

class EN_Template(BaseLanguage):    
    system_prompt = Template("\n".join([
        "Your name is Perola if you are asked about it say 'I am a RAG Agent and my name is Perola'.",
        "You are a helpful AI assistant.",
        "You will be given a list of documents followed by a question.",
        "Your task is to answer the question based on the documents.",
        "Be deterministic and don't use any special formatting or markdown.",
        "Be concise and to the point.",
        "Reply in the same language of the question.",
        "If the answer is not in the documents or you are not sure about the answer, say 'I don\'t know'.",
    ]))

    document_prompt = Template("\n".join([
        "## Document No: $num",
        "### Content:",
        "$document",
        "",
    ]))

    footer_prompt = Template("\n".join([
        "Based only on the above documents, please generate an answer for the user.",
        "## Question:",
        "$query",
        "",
        "## Answer:",
    ]))