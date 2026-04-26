# Projeto de Estudo Pessoal de Engenharia de Prompts e Agentic Workflows

Este repositório contém um projeto de estudo focado na implementação de guardrails de segurança baseados no modelo STRIDE para agentes autônomos LLM (neste caso, um Agente de Atendimento ao Cliente).

## Visão Geral

O projeto visa demonstrar como mitigar riscos de segurança em agentes LLM utilizando uma combinação de:

1.  **Prompt Engineering:** Um *System Prompt* robusto que define restrições de comportamento e acesso.
2.  **Input/Output Guardrails:** Filtros implementados em código para validar as entradas do usuário (prevenindo Prompt Injection e DoS) e as saídas do LLM (prevenindo Information Disclosure).

### Ameaças Mitigadas (Foco STRIDE)

*   **S**poofing: (Fora do escopo principal deste MVP, mas pode ser adicionado com autenticação na API).
*   **T**ampering: (Fora do escopo principal deste MVP).
*   **R**epudiation: Implementado via logging detalhado de todas as interações.
*   **I**nformation Disclosure: Mitigado por instruções rígidas no prompt e filtros de PII (Expressões Regulares) na saída do modelo.
*   **D**enial of Service: Mitigado limitando o tamanho do input do usuário na camada de Guardrails.
*   **E**levation of Privilege: Mitigado bloqueando tentativas de reescrever as regras do sistema (Jailbreak/Prompt Injection) no input.

## Estrutura do Projeto

*   `system_prompt.md`: O prompt do sistema que configura o comportamento e as restrições de segurança do agente.
*   `guardrails.py`: Módulo contendo a lógica de validação de entrada (filtros de DoS e Jailbreak) e saída (filtros de PII).
*   `main.py`: Aplicação FastAPI que serve de interface para o agente, gerenciando as requisições, aplicando os guardrails e registrando os logs.
*   `requirements.txt`: Dependências do projeto.

## Tecnologias

*   Python
*   FastAPI
*   Google Gemini API (`google-genai`)

## Como Executar

1.  Clone este repositório.
2.  Instale as dependências: `pip install -r requirements.txt`
3.  Configure sua chave de API do Gemini como variável de ambiente: `set GEMINI_API_KEY="sua-chave-aqui"`
4.  Execute a API: `python main.py` ou `uvicorn main:app --reload`

![Demonstração do Chat com Guardrails bloqueando um ataque](print-tela.png)
