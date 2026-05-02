# 🚀 Knowledge Pilot — Assistente de IA com RAG + Agente

> Projeto de portfólio em Python: **RAG (Retrieval Augmented Generation)** + **Agente de IA** para perguntas em linguagem natural sobre seus documentos. Pensado para chamar a atenção de grandes empresas que usam IA em bases de conhecimento.

---

## 💡 Por que este projeto impressiona empresas?

| O que você mostra | Por que importa |
|-------------------|-----------------|
| **RAG** | Tecnologia usada por Google, Microsoft e startups para chatbots internos e busca em documentos. |
| **Agente com ferramentas** | Tendência atual em IA: o modelo decide quando buscar documentos, resumir ou responder. |
| **API REST (FastAPI)** | Backend profissional, pronto para integração. |
| **Stack moderna** | LangChain, embeddings, vector store (ChromaDB), LLM (OpenAI ou Ollama). |
| **Código limpo e documentado** | Demonstra boas práticas e capacidade de entregar em produção. |

---

## 🎯 O que o sistema faz

1. **Upload de documentos** (PDF, TXT) para sua “base de conhecimento”.
2. **Perguntas em linguagem natural**: “Qual é o prazo do projeto X?” ou “Resuma o capítulo 3”.
3. **Respostas fundamentadas**: a IA busca trechos relevantes nos documentos e gera respostas com citações.
4. **Agente inteligente**: pode resumir um documento, comparar dois trechos ou listar tópicos, usando ferramentas (tools).

---

## 🛠️ Stack técnica

- **Python 3.10+**
- **FastAPI** — API REST
- **LangChain** — orquestração RAG e agente
- **ChromaDB** — banco vetorial (embeddings)
- **Ollama** (local) ou **OpenAI** — modelo de linguagem
- **Sentence Transformers** ou **OpenAI Embeddings** — vetorização de texto

---

## 📁 Estrutura do projeto

```
knowledge_pilot/
├── app/
│   ├── main.py          # API FastAPI
│   ├── rag.py           # Pipeline RAG (chunks, embeddings, busca)
│   ├── agent.py         # Agente com ferramentas
│   ├── models.py        # Schemas Pydantic
│   └── config.py        # Configurações e env
├── documents/           # Pasta para uploads (opcional)
├── .env.example
├── requirements.txt
└── README.md
```

---

## ⚡ Como rodar

### 1. Ambiente virtual e dependências

```bash
python -m venv venv
venv\Scripts\activate   # Windows
pip install -r requirements.txt
```

**Importante (Windows):** no Cursor use **Python: Select Interpreter** e aponte para `venv\Scripts\python.exe`. Se aparecer `ModuleNotFoundError` (ex.: `langchain_chroma`), você está rodando com outro Python — não o do venv.

**Atalho:** na raiz do projeto, execute `.\run.ps1` no PowerShell (instala deps no venv e sobe o servidor).

### 2. Variáveis de ambiente

Copie `.env.example` para `.env` e ajuste:

- Para **Ollama** (gratuito, local): use `LLM_MODEL=llama3.2` e deixe `OPENAI_API_KEY` em branco se não for usar OpenAI.
- Para **OpenAI**: defina `OPENAI_API_KEY` e opcionalmente `EMBEDDING_MODEL`.

### 3. Subir a API

```bash
uvicorn app.main:app --reload
```

Acesse: **http://localhost:8000** (API) e **http://localhost:8000/docs** (Swagger).

### 4. Interface web (opcional)

Abra `static/index.html` no navegador ou sirva pela própria FastAPI (rota `/`).

---

## 📌 Próximos passos para o portfólio

- [ ] Adicionar testes (pytest) para RAG e API
- [ ] Docker + docker-compose para rodar com um comando
- [ ] Deploy em Hugging Face Spaces ou Railway com demo ao vivo
- [ ] Vídeo curto ou GIF no README mostrando: upload → pergunta → resposta com citação

---

## 📄 Licença

MIT — use e adapte para seu portfólio.
