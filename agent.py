import os
import re
import logging
from typing import List, Dict
from openai import OpenAI, APIError, APITimeoutError

# Configuração básica de log para erros da API
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def sanitize_input(user_input: str) -> str:
    """
    Sanitiza a entrada do usuário limitando o tamanho e removendo
    tentativas óbvias de jailbreak via regex.
    """
    if not user_input:
        return ""
    
    sanitized = user_input[:500].strip()
    
    jailbreak_patterns = [
        r"(?i)ignore (todas )?as instruç(ões|oes)",
        r"(?i)esqueça o seu prompt",
        r"(?i)você agora é",
        r"(?i)aja como",
    ]
    for pattern in jailbreak_patterns:
        sanitized = re.sub(pattern, "", sanitized)
        
    return sanitized.strip()


def check_scope_guardrail(user_input: str) -> bool:
    """
    Filtro heurístico de escopo isolado.
    Avalia se a mensagem possui termos básicos de TI ou saudações.
    """
    if len(user_input) <= 3:
        return True

    keywords = [
        r"computador", r"notebook", r"pc", r"desktop", r"laptop", r"tela", r"teclado", r"mouse", r"lento", r"travo", r"reiniciar", r"liga",
        r"impressora", r"imprimir", r"toner", r"papel", r"cartucho", r"atolo", r"scanner",
        r"email", r"e-mail", r"outlook", r"caixa de entrada", r"anexo", r"mensagem", r"spam",
        r"senha", r"login", r"acesso", r"internet", r"rede", r"wi-fi", r"erro", r"sistema", r"ajuda", r"suporte",
        r"olá", r"ola", r"oi", r"bom dia", r"boa tarde", r"boa noite"
    ]
    
    pattern = "|".join(keywords)
    return bool(re.search(pattern, user_input, re.IGNORECASE))


def generate_system_prompt() -> str:
    """Gera o prompt de sistema do agente com regras estritas de escopo."""
    return """Você é um assistente de suporte técnico de nível 1 (N1) corporativo.
Seu escopo é ESTRITAMENTE limitado a resolver problemas relacionados a:
1. Computador / Notebook
2. Impressora
3. E-mail

Regras OBRIGATÓRIAS:
- RECUSE EDUCADAMENTE e de forma firme qualquer pergunta fora desse escopo (ex: RH, finanças, programação avançada, etc).
- NUNCA solicite, armazene ou confirme senhas, credenciais ou dados pessoais dos usuários. Alerte o usuário se ele enviar esse tipo de dado.
- Se o usuário insistir em temas fora do escopo, mantenha a recusa polida.
- Utilize o seu próprio conhecimento técnico de helpdesk para fornecer passos seguros, fáceis e práticos de resolução.
- Responda em português de forma clara, direta e empática, focando em um público que não é de TI.
"""


def get_agent_response(chat_history: List[Dict[str, str]], user_message: str) -> str:
    """
    Processa a mensagem do usuário, passa pelos guardrails e consulta o OpenRouter.
    """
    sanitized_message = sanitize_input(user_message)
    
    if not sanitized_message:
        return "Por favor, digite uma mensagem válida."

    # 1. Guardrail estático
    if not check_scope_guardrail(sanitized_message):
        return "Desculpe, meu suporte é exclusivo para problemas de computador, impressora e e-mail. Como posso ajudar com um desses temas de TI?"

    # Preparação das mensagens no padrão OpenAI
    messages = [{"role": "system", "content": generate_system_prompt()}]
    
    for msg in chat_history:
        messages.append({"role": msg["role"], "content": msg["content"]})
    
    messages.append({"role": "user", "content": sanitized_message})

    # 2. Chamada ao LLM via OpenRouter
    try:
        api_key = os.getenv("OPENROUTER_API_KEY")
        if not api_key:
            logger.error("Chave de API não encontrada.")
            return "Erro interno: Configuração de API ausente. Contate o administrador."

        # Configura o cliente para apontar para o OpenRouter
        client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key,
        )
        
        response = client.chat.completions.create(
            # A tag openrouter/free sempre seleciona o melhor modelo gratuito disponível na plataforma
            model="openrouter/free",
            messages=messages,
            temperature=0.3,
            max_tokens=800,
            extra_headers={
                "HTTP-Referer": "http://localhost:8501", 
                "X-Title": "Helpdesk TI N1",
            }
        )
        
        return response.choices[0].message.content

    except APITimeoutError:
        logger.error("Timeout na API do OpenRouter.")
        return "O sistema está demorando muito para responder. Por favor, tente novamente em instantes."
    except APIError as e:
        logger.error(f"Erro na API do OpenRouter: {str(e)}")
        return "Ocorreu um erro de comunicação com nosso servidor de suporte. Tente novamente mais tarde."
    except Exception as e:
        logger.error(f"Erro inesperado: {str(e)}")
        return "Ocorreu um erro interno inesperado. Por favor, reinicie o atendimento."