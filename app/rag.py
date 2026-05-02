"""
Pipeline RAG: carregar documentos, fragmentar, gerar embeddings e buscar.
Usa ChromaDB como vector store e Sentence Transformers ou OpenAI para embeddings.
"""
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.vectorstores import VectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import get_settings


def get_embeddings() -> Embeddings:
    """Retorna o modelo de embeddings (OpenAI, HuggingFace ou Ollama)."""
    settings = get_settings()
    if settings.openai_api_key:
        from langchain_openai import OpenAIEmbeddings
        return OpenAIEmbeddings(
            model=settings.embedding_model or "text-embedding-3-small",
            api_key=settings.openai_api_key,
        )
    try:
        import sentence_transformers  # noqa: F401
        from langchain_community.embeddings import HuggingFaceEmbeddings

        return HuggingFaceEmbeddings(
            model_name=settings.embedding_model or "all-MiniLM-L6-v2",
            model_kwargs={"device": "cpu"},
        )
    except ImportError:
        from langchain_community.embeddings import OllamaEmbeddings

        return OllamaEmbeddings(model=settings.ollama_embedding_model)


def get_vector_store() -> VectorStore:
    """Retorna o ChromaDB persistido (import tardio evita erro se o interpretador não tiver deps)."""
    from langchain_chroma import Chroma

    return Chroma(
        collection_name="knowledge_pilot",
        embedding_function=get_embeddings(),
        persist_directory=get_settings().chroma_persist_dir,
    )


def load_document(file_path: Path) -> list[Document]:
    """Carrega um documento (PDF ou TXT) em uma lista de Document."""
    suffix = file_path.suffix.lower()
    if suffix == ".pdf":
        loader = PyPDFLoader(str(file_path))
    elif suffix == ".txt":
        loader = TextLoader(str(file_path), encoding="utf-8")
    else:
        raise ValueError(f"Formato não suportado: {suffix}. Use .pdf ou .txt")
    return loader.load()


def load_text_as_document(text: str, source_id: str = "upload") -> list[Document]:
    """Cria um Document a partir de texto bruto."""
    return [Document(page_content=text.strip(), metadata={"source": source_id})]


def ingest_documents(
    documents: list[Document],
    vector_store: VectorStore | None = None,
    chunk_size: int = 800,
    chunk_overlap: int = 150,
) -> int:
    """
    Fragmenta os documentos e adiciona ao vector store.
    Retorna o número de chunks criados.
    """
    if vector_store is None:
        vector_store = get_vector_store()
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(documents)
    if not chunks:
        return 0
    vector_store.add_documents(chunks)
    return len(chunks)


def build_rag_chain(vector_store: VectorStore | None = None, k: int = 4):
    """
    Monta a chain RAG: busca os k trechos mais relevantes e gera a resposta.
    Retorna uma chain que recebe {"question": str} e devolve str (answer).
    """
    from app.agent import get_llm

    if vector_store is None:
        vector_store = get_vector_store()
    retriever = vector_store.as_retriever(search_kwargs={"k": k})

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "Responda com base APENAS nos trechos de contexto abaixo. "
                "Se a informação não estiver nos trechos, diga que não encontrou. "
                "Cite brevemente a fonte quando relevante.",
            ),
            ("human", "Contexto:\n{context}\n\nPergunta: {question}"),
        ]
    )

    def format_docs(docs):
        return "\n\n---\n\n".join(
            f"[Fonte: {d.metadata.get('source', 'N/A')}]\n{d.page_content}" for d in docs
        )

    chain = (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | prompt
        | get_llm()
        | StrOutputParser()
    )
    return chain


def query_rag(
    question: str,
    vector_store: VectorStore | None = None,
    k: int = 4,
) -> tuple[str, list[dict]]:
    """
    Executa a busca RAG: retorna (resposta, lista de trechos usados).
    Cada trecho é um dict com content, source, page.
    """
    vs = vector_store or get_vector_store()
    retriever = vs.as_retriever(search_kwargs={"k": k})
    docs = retriever.invoke(question)

    sources = [
        {
            "content": d.page_content,
            "source": d.metadata.get("source", ""),
            "page": d.metadata.get("page"),
        }
        for d in docs
    ]

    chain = build_rag_chain(vs, k=k)
    answer = chain.invoke(question)
    return answer, sources
