import streamlit as st
from dotenv import load_dotenv
from agent import get_agent_response

# Carrega variáveis de ambiente (.env)
load_dotenv()

# Configuração da página Streamlit
st.set_page_config(page_title="Helpdesk TI N1", page_icon="💻")
st.title("Atendimento Helpdesk - Nível 1")
st.caption("Suporte automatizado para problemas de: Computador/Notebook, Impressora e E-mail.")

# Inicialização do estado da sessão para histórico de chat
if "messages" not in st.session_state:
    st.session_state.messages = []

# Função auxiliar para limpar histórico
def clear_chat():
    st.session_state.messages = []

# Botão para reiniciar o atendimento
st.button("Reiniciar Atendimento", on_click=clear_chat)

# Renderização do histórico de mensagens na UI
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Captura do input do usuário via UI
if prompt := st.chat_input("Descreva seu problema (computador, impressora ou e-mail):"):
    
    with st.chat_message("user"):
        st.markdown(prompt)
    
    with st.spinner("Analisando..."):
        response = get_agent_response(st.session_state.messages, prompt)
    
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.session_state.messages.append({"role": "assistant", "content": response})
    
    with st.chat_message("assistant"):
        st.markdown(response)