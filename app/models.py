"""Schemas Pydantic para a API."""
from pydantic import BaseModel, Field


class QuestionRequest(BaseModel):
    """Pergunta do usuário."""

    question: str = Field(..., min_length=1, description="Pergunta em linguagem natural")
    use_agent: bool = Field(
        default=False,
        description="Se True, usa o agente com ferramentas (resumir, buscar, etc.)",
    )


class SourceChunk(BaseModel):
    """Trecho de documento usado como contexto."""

    content: str
    source: str = ""
    page: int | None = None


class AnswerResponse(BaseModel):
    """Resposta da IA com citações."""

    answer: str
    sources: list[SourceChunk] = Field(default_factory=list)


class IngestRequest(BaseModel):
    """Request para ingestão de texto (alternativa ao upload)."""

    text: str = Field(..., min_length=1)
    source_id: str = Field(default="upload", description="Identificador do documento")


class IngestResponse(BaseModel):
    """Resposta da ingestão."""

    source_id: str
    chunks_created: int
    message: str
