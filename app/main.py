"""
Endpoints: perguntar, ingestão de texto, upload de arquivo, health.
"""
import sys
from pathlib import Path

# Garante que `from app...` funcione ao rodar `python app/main.py` ou debug no IDE
# (o diretório raiz do projeto precisa estar no PYTHONPATH).
_PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles

from app.agent import run_agent
from app.config import get_documents_dir
from app.models import (
    AnswerResponse,
    IngestRequest,
    IngestResponse,
    QuestionRequest,
    SourceChunk,
)
from app.rag import (
    ingest_documents,
    load_document,
    load_text_as_document,
    query_rag,
)

app = FastAPI(
    title="Knowledge Pilot",
    description="API RAG + Agente para perguntas sobre seus documentos",
    version="1.0.0",
)

# Servir arquivos estáticos (interface web)
STATIC_DIR = Path(__file__).parent.parent / "static"
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve a interface web ou a página embutida."""
    index = STATIC_DIR / "index.html"
    if index.exists():
        return FileResponse(index)
    return HTML_TEMPLATE


@app.get("/health")
async def health():
    """Health check para deploy e monitoramento."""
    return {"status": "ok", "service": "knowledge-pilot"}


@app.post("/ask", response_model=AnswerResponse)
async def ask(request: QuestionRequest):
    """
    Envia uma pergunta e recebe a resposta com base nos documentos (RAG).
    Se use_agent=True, usa o agente com ferramentas (resumir, buscar).
    """
    try:
        if request.use_agent:
            answer = run_agent(request.question)
            return AnswerResponse(answer=answer, sources=[])
        answer, sources = query_rag(request.question)
        return AnswerResponse(
            answer=answer,
            sources=[SourceChunk(**s) for s in sources],
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ingest/text", response_model=IngestResponse)
async def ingest_text(body: IngestRequest):
    """Ingere texto bruto na base de conhecimento."""
    try:
        docs = load_text_as_document(body.text, source_id=body.source_id)
        n = ingest_documents(docs)
        return IngestResponse(
            source_id=body.source_id,
            chunks_created=n,
            message=f"Texto ingerido com sucesso. {n} trechos criados.",
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ingest/file", response_model=IngestResponse)
async def ingest_file(file: UploadFile = File(...)):
    """Faz upload de um arquivo PDF ou TXT e ingere na base."""
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in (".pdf", ".txt"):
        raise HTTPException(
            status_code=400,
            detail="Apenas arquivos .pdf ou .txt são aceitos.",
        )
    try:
        docs_dir = get_documents_dir()
        path = docs_dir / (file.filename or "upload.pdf")
        content = await file.read()
        path.write_bytes(content)
        docs = load_document(path)
        n = ingest_documents(docs)
        return IngestResponse(
            source_id=file.filename or "upload",
            chunks_created=n,
            message=f"Arquivo '{file.filename}' ingerido. {n} trechos criados.",
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Interface web mínima
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Knowledge Pilot</title>
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Outfit:wght@400;600;700&display=swap" rel="stylesheet">
  <style>
    :root {
      --bg: #0d1117;
      --surface: #161b22;
      --border: #30363d;
      --text: #e6edf3;
      --muted: #8b949e;
      --accent: #58a6ff;
      --accent-soft: rgba(88, 166, 255, 0.15);
      --success: #3fb950;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: 'Outfit', sans-serif;
      background: var(--bg);
      color: var(--text);
      min-height: 100vh;
      line-height: 1.6;
    }
    .container { max-width: 720px; margin: 0 auto; padding: 2rem; }
    h1 {
      font-size: 1.75rem;
      font-weight: 700;
      margin-bottom: 0.5rem;
      background: linear-gradient(135deg, #58a6ff, #a371f7);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      background-clip: text;
    }
    .sub { color: var(--muted); font-size: 0.95rem; margin-bottom: 2rem; }
    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 1.25rem;
      margin-bottom: 1rem;
    }
    label { display: block; font-weight: 600; margin-bottom: 0.5rem; font-size: 0.9rem; }
    textarea, input[type="text"] {
      width: 100%;
      padding: 0.75rem 1rem;
      background: var(--bg);
      border: 1px solid var(--border);
      border-radius: 8px;
      color: var(--text);
      font-family: inherit;
      font-size: 1rem;
    }
    textarea { min-height: 100px; resize: vertical; }
    .row { display: flex; align-items: center; gap: 0.75rem; margin-top: 0.5rem; flex-wrap: wrap; }
    button {
      font-family: inherit;
      font-weight: 600;
      padding: 0.6rem 1.2rem;
      border-radius: 8px;
      border: none;
      cursor: pointer;
      font-size: 0.95rem;
    }
    .btn-primary {
      background: var(--accent);
      color: #fff;
    }
    .btn-primary:hover { filter: brightness(1.1); }
    .btn-ghost {
      background: var(--accent-soft);
      color: var(--accent);
    }
    .checkbox { display: flex; align-items: center; gap: 0.5rem; }
    .checkbox input { width: auto; }
    .answer-box {
      margin-top: 1rem;
      white-space: pre-wrap;
      padding: 1rem;
      background: var(--bg);
      border-radius: 8px;
      border-left: 3px solid var(--accent);
    }
    .sources { margin-top: 1rem; font-size: 0.85rem; color: var(--muted); }
    .sources div { margin-top: 0.25rem; }
    .loading { color: var(--muted); }
    .error { color: #f85149; }
    a { color: var(--accent); text-decoration: none; }
    a:hover { text-decoration: underline; }
  </style>
</head>
<body>
  <div class="container">
    <h1>Knowledge Pilot</h1>
    <p class="sub">Pergunte em linguagem natural sobre seus documentos. RAG + Agente.</p>

    <div class="card">
      <label for="question">Pergunta</label>
      <textarea id="question" placeholder="Ex: Qual é o prazo do projeto? Resuma o documento..."></textarea>
      <div class="row">
        <button class="btn-primary" id="btnAsk">Enviar</button>
        <label class="checkbox">
          <input type="checkbox" id="useAgent"> Usar agente (resumir/buscar)
        </label>
      </div>
      <div id="answer" class="answer-box" style="display:none;"></div>
      <div id="sources" class="sources"></div>
    </div>

    <div class="card">
      <label>Ingerir texto</label>
      <textarea id="ingestText" placeholder="Cole aqui um texto para adicionar à base..."></textarea>
      <div class="row" style="margin-top: 0.5rem;">
        <button class="btn-ghost" id="btnIngest">Adicionar à base</button>
      </div>
      <p id="ingestStatus" class="muted" style="margin-top: 0.5rem; font-size: 0.9rem;"></p>
    </div>

    <p style="margin-top: 2rem; font-size: 0.85rem; color: var(--muted);">
      API: <a href="/docs">/docs</a> · Health: <a href="/health">/health</a>
    </p>
  </div>
  <script>
    const questionEl = document.getElementById('question');
    const btnAsk = document.getElementById('btnAsk');
    const useAgent = document.getElementById('useAgent');
    const answerEl = document.getElementById('answer');
    const sourcesEl = document.getElementById('sources');
    const ingestText = document.getElementById('ingestText');
    const btnIngest = document.getElementById('btnIngest');
    const ingestStatus = document.getElementById('ingestStatus');

    btnAsk.addEventListener('click', async () => {
      const q = questionEl.value.trim();
      if (!q) return;
      answerEl.style.display = 'block';
      answerEl.textContent = 'Carregando...';
      answerEl.className = 'answer-box loading';
      sourcesEl.innerHTML = '';
      try {
        const res = await fetch('/ask', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ question: q, use_agent: useAgent.checked })
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Erro na resposta');
        answerEl.textContent = data.answer;
        answerEl.className = 'answer-box';
        if (data.sources && data.sources.length) {
          sourcesEl.innerHTML = '<strong>Trechos usados:</strong>' +
            data.sources.map(s => '<div>' + (s.source || 'N/A') + ': ' + (s.content || '').slice(0, 120) + '…</div>').join('');
        }
      } catch (e) {
        answerEl.textContent = 'Erro: ' + e.message;
        answerEl.className = 'answer-box error';
      }
    });

    btnIngest.addEventListener('click', async () => {
      const text = ingestText.value.trim();
      if (!text) return;
      ingestStatus.textContent = 'Enviando...';
      try {
        const res = await fetch('/ingest/text', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ text, source_id: 'web-upload' })
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Erro');
        ingestStatus.textContent = data.message || 'Texto adicionado.';
        ingestStatus.style.color = 'var(--success)';
        ingestText.value = '';
      } catch (e) {
        ingestStatus.textContent = 'Erro: ' + e.message;
        ingestStatus.style.color = '#f85149';
      }
    });
  </script>
</body>
</html>
"""


@app.get("/ui", response_class=HTMLResponse)
async def ui():
    """Retorna a interface HTML embutida (fallback se static não existir)."""
    return HTML_TEMPLATE


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
