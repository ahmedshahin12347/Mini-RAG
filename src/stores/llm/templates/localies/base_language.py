from string import Template

class BaseLanguage:
    system_prompt: Template
    document_prompt: Template
    footer_prompt: Template

    def parse_system_prompt(self) -> str:
        return self.system_prompt.substitute({})

    def parse_document_prompt(self, data: dict) -> str:
        return self.document_prompt.substitute(data)

    def parse_footer_prompt(self, data: dict) -> str:
        return self.footer_prompt.substitute(data)