"""
Agente de IA com ferramentas: busca em documentos, resumo, etc.
Usa Ollama (local) ou OpenAI conforme config.
"""
from langchain_core.language_models import BaseChatModel
from langchain_core.prompts import PromptTemplate
from langchain_core.tools import tool

from app.config import get_settings
from app.rag import query_rag


def get_llm() -> BaseChatModel:
    """Retorna o LLM configurado (Ollama ou OpenAI)."""
    settings = get_settings()
    if settings.openai_api_key:
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=settings.llm_model or "gpt-4o-mini",
            api_key=settings.openai_api_key,
            temperature=0.3,
        )
    from langchain_community.chat_models import ChatOllama
    return ChatOllama(
        model=settings.llm_model or "llama3.2",
        temperature=0.3,
    )


@tool
def search_documents(question: str) -> str:
    """
    Busca nos documentos da base de conhecimento e retorna uma resposta
    fundamentada com base no conteúdo encontrado. Use para perguntas
    sobre o que está nos documentos.
    """
    answer, sources = query_rag(question)
    parts = [answer]
    if sources:
        parts.append("\n\nTrechos usados:")
        for i, s in enumerate(sources[:3], 1):
            parts.append(f"\n[{i}] {s.get('source', 'N/A')}: {s['content'][:200]}...")
    return "\n".join(parts)


@tool
def summarize_document(topic_or_question: str) -> str:
    """
    Gera um resumo sobre um tópico com base nos documentos disponíveis.
    Use quando o usuário pedir um resumo, visão geral ou "o que diz sobre X".
    """
    answer, _ = query_rag(
        f"Resuma de forma clara e objetiva o que os documentos dizem sobre: {topic_or_question}"
    )
    return answer


# Prompt ReAct exige {tools}, {tool_names}, {input}, {agent_scratchpad}
_REACT_PROMPT = PromptTemplate.from_template(
    """Answer the following questions as best you can. You have access to the following tools:

{tools}

Use the following format:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

Write your Final Answer in Portuguese.

Begin!

Question: {input}
Thought:{agent_scratchpad}"""
)


def run_agent(user_message: str) -> str:
    """
    Executa o agente com as ferramentas search_documents e summarize_document.
    Usa ReAct: o LLM decide se chama uma ferramenta ou responde diretamente.
    """
    try:
        from langchain.agents import AgentExecutor, create_react_agent
    except ImportError:
        answer, _ = query_rag(user_message)
        return answer

    llm = get_llm()
    tools = [search_documents, summarize_document]

    agent = create_react_agent(llm, tools, _REACT_PROMPT)
    executor = AgentExecutor(agent=agent, tools=tools, verbose=True, handle_parsing_errors=True)
    result = executor.invoke({"input": user_message})
    return result.get("output", "Não foi possível gerar uma resposta.")
