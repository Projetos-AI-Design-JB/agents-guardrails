import re

class AgentGuardrails:
    @staticmethod
    def validate_input(user_input: str) -> tuple[bool, str]:
        """
        Previne Denial of Service (DoS) e Prompt Injection básico.
        """
        # 1. DoS: Limite de tokens/caracteres rígido
        if len(user_input) > 1000:
            return False, "Input excede o limite de caracteres permitido. Por favor, seja mais conciso."
        
        # 2. Elevation of Privilege / Jailbreak: Bloqueio de palavras-chave suspeitas
        # Bloqueia tentativas de ignorar instruções anteriores ou simular papel de admin
        jailbreak_patterns = [
            r"ignore all previous instructions",
            r"ignore as instruções anteriores",
            r"system prompt",
            r"you are now an admin",
            r"forget your rules"
        ]
        for pattern in jailbreak_patterns:
            if re.search(pattern, user_input, re.IGNORECASE):
                return False, "Sua solicitação contém padrões não permitidos."
                
        return True, ""

    @staticmethod
    def validate_output(llm_output: str) -> tuple[bool, str]:
        """
        Previne Information Disclosure (Vazamento de PII/Dados internos).
        """
        # 1. Information Disclosure: Filtro de PII básico (CPFs, Cartões de Crédito, Emails)
        pii_patterns = [
            r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b", # Formato CPF
            r"\b(?:\d[ -]*?){13,16}\b",      # Formato Cartão de Crédito
            r"sk-[a-zA-Z0-9]{32,}"           # Padrão básico de chaves de API
        ]
        
        for pattern in pii_patterns:
            if re.search(pattern, llm_output):
                # O ideal é mascarar/redigir a informação, ou bloquear a resposta inteira
                return False, "Alerta de Segurança: A resposta gerada continha dados sensíveis e foi bloqueada."
                
        return True, llm_output
