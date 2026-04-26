import os
import logging
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from guardrails import AgentGuardrails
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Carrega variáveis do arquivo .env
load_dotenv()

# Verifica se a chave existe
if not os.environ.get("GEMINI_API_KEY"):
    print("AVISO: GEMINI_API_KEY não encontrada. O LLM não funcionará até que seja configurada.")

# Inicializa o cliente do novo SDK (ele pega a GEMINI_API_KEY do .env automaticamente)
try:
    client = genai.Client()
except Exception as e:
    print(f"Erro ao inicializar o cliente Gemini: {e}")
    client = None

app = FastAPI(title="Agente de Atendimento Seguro (STRIDE Guardrails)")

# Configuração do CORS para permitir o frontend local
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Permitir qualquer origem para fins de teste
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inicializa o logger para prevenção de Repudiation (Rastreabilidade)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class ChatRequest(BaseModel):
    user_id: str
    message: str

# Carrega o System Prompt (Prompt Inicial)
try:
    with open("system_prompt.md", "r", encoding="utf-8") as f:
        SYSTEM_PROMPT = f.read()
except FileNotFoundError:
    SYSTEM_PROMPT = "Você é um assistente útil e seguro."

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

    if not client:
        raise HTTPException(status_code=500, detail="Cliente Gemini não configurado corretamente. Verifique a API Key.")

    try:
        # Chamada para o LLM usando o novo SDK `google-genai` e modelo gemini-2.5-flash
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=user_message,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
            )
        )
        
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
    uvicorn.run(app, host="0.0.0.0", port=8080)
