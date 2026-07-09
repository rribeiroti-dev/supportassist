## Passo a Passo de Instalação

1. Clone o repositório e crie o ambiente virtual:
   `python -m venv .venv`
2. Ative o ambiente:
   - Windows: `.venv\Scripts\activate`
   - Linux/Mac: `source .venv/bin/activate`
3. Instale as dependências:
   `pip install -r requirements.txt`
4. **Configuração da Chave de API:**
   - Copie o arquivo `.env.example` para `.env`
   - Crie uma conta em [OpenRouter.ai](https://openrouter.ai/), gere uma chave e insira no arquivo `.env`:
     ```env
     OPENROUTER_API_KEY=sk-or-v1-...
     ```
5. Execute a aplicação:
   `streamlit run app.py`