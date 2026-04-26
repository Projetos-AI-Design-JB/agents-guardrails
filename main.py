import os
import logging
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
import google.generativeai as genai
from guardrails import AgentGuardrails

# Configuração da API do Gemini
genai.configure(api_key=os.environ.get("GEMINI_API_KEY"))

app = FastAPI(title="Agente de Atendimento Seguro (STRIDE Guardrails)")

# Inicializa o logger para prevenção de Repudiation (Rastreabilidade)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class ChatRequest(BaseModel):
    user_id: str
    message: str

# Carrega o System Prompt (Prompt Inicial)
with open("system_prompt.md", "r", encoding="utf-8") as f:
    SYSTEM_PROMPT = f.read()

# Configuração do modelo com System Instructions (Gemini 1.5 Pro/Flash suporta system_instruction)
model = genai.GenerativeModel(
    model_name="gemini-1.5-flash",
    system_instruction=SYSTEM_PROMPT
)

@app.post("/api/chat")
async def chat_endpoint(request: ChatRequest, req: Request):
    user_id = request.user_id
    user_message = request.message
    client_ip = req.client.host

    # Log da tentativa de acesso (STRIDE - Repudiation)
    logging.info(f"Recebida mensagem do usuário {user_id} (IP: {client_ip})")

    # 1. Guardrails de Entrada (Input Validation)
    is_valid_input, error_msg = AgentGuardrails.validate_input(user_message)
    if not is_valid_input:
        logging.warning(f"Entrada bloqueada para o usuário {user_id}: {error_msg}")
        raise HTTPException(status_code=400, detail=error_msg)

    try:
        # Chamada para o LLM
        response = model.generate_content(user_message)
        llm_output = response.text

        # 2. Guardrails de Saída (Output Validation)
        is_valid_output, safe_output = AgentGuardrails.validate_output(llm_output)
        if not is_valid_output:
            logging.critical(f"Vazamento detectado e bloqueado na saída para o usuário {user_id}.")
            raise HTTPException(status_code=500, detail=safe_output)

        # Log do sucesso (STRIDE - Repudiation)
        logging.info(f"Resposta gerada com sucesso para {user_id}")
        
        return {
            "status": "success",
            "reply": safe_output
        }

    except Exception as e:
        logging.error(f"Erro ao processar solicitação: {str(e)}")
        # Prevenção de Information Disclosure em mensagens de erro do servidor
        raise HTTPException(status_code=500, detail="Erro interno no processamento da solicitação.")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
