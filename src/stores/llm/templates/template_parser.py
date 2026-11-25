from stores.llm.LLMEnum import LanguageEnum

from .localies import EN_Template,AR_Template


class TemplateParser:
    def __init__(self, language=None):
        self.default_language = LanguageEnum.EN.value        
        languages = {
            LanguageEnum.AR.value: AR_Template(),
            LanguageEnum.EN.value: EN_Template()
        }
        self.language = language if language in languages else self.default_language
        self.template = languages[self.language]

    def parse_system_prompt(self):
        return self.template.parse_system_prompt()

    def parse_document_prompt(self, doc_data: dict):
        return self.template.parse_document_prompt(doc_data)

    def parse_footer_prompt(self, data: dict):
        return self.template.parse_footer_prompt(data)
    
    def parse_all_prompt(self, docs: list[dict], query: str):
        system_prompt = self.parse_system_prompt()
        document_prompt = "\n".join(self.parse_document_prompt(d) for d in docs)
        footer_prompt = self.parse_footer_prompt(data={"query":query})
        return system_prompt, document_prompt, footer_prompt
