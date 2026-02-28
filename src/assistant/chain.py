"""Pipeline LangChain que integra a LLM customizada e ferramentas."""

from pathlib import Path
from typing import Optional, Any

from config.settings import MODEL_PATH
from config.limits import REQUIRED_DISCLAIMER
from src.assistant.prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE


def _stub_llm(query: str, patient_context: Optional[dict]) -> str:
    """Resposta padrão quando o modelo não está carregado (contexto + disclaimer)."""
    ctx_str = ""
    if patient_context:
        import json
        ctx_str = json.dumps(patient_context, ensure_ascii=False, indent=2)
    return (
        f"Consulta: {query}\n"
        + (f"Contexto do paciente:\n{ctx_str}\n\n" if ctx_str else "")
        + REQUIRED_DISCLAIMER
    )


def build_assistant_chain(
    model_path: Optional[Path] = None,
    use_tools: bool = True,
) -> Any:
    """
    Constrói o pipeline LangChain: LLM fine-tunada (ou stub) + prompt com disclaimer.

    Se existir modelo em model_path (config.json), tenta carregar HuggingFacePipeline;
    caso contrário usa resposta contextualizada com REQUIRED_DISCLAIMER.

    Args:
        model_path: Caminho do modelo fine-tunado. Default: config MODEL_PATH.
        use_tools: Se True, ferramentas podem ser adicionadas (consulta prontuário).

    Returns:
        Objeto chain (LCEL) ou runnable que aceita {"query", "patient_context"}.
    """
    model_path = Path(model_path or MODEL_PATH)
    llm = None
    if model_path.exists() and (model_path / "config.json").exists():
        try:
            from langchain_community.llms import HuggingFacePipeline
            from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
            import torch
            tokenizer = AutoTokenizer.from_pretrained(str(model_path), trust_remote_code=True)
            model = AutoModelForCausalLM.from_pretrained(
                str(model_path), trust_remote_code=True, torch_dtype=torch.float16
            )
            pipe = pipeline(
                "text-generation",
                model=model,
                tokenizer=tokenizer,
                max_new_tokens=256,
                do_sample=True,
                temperature=0.3,
            )
            llm = HuggingFacePipeline(pipeline=pipe)
        except Exception:
            llm = None

    try:
        from langchain_core.prompts import ChatPromptTemplate
        from langchain_core.runnables import RunnableLambda
        from langchain_core.output_parsers import StrOutputParser
    except ImportError:
        return None

    def run_stub(inp: dict) -> str:
        return _stub_llm(inp.get("query", ""), inp.get("patient_context_dict"))

    if llm is not None:
        prompt = ChatPromptTemplate.from_messages([
            ("system", SYSTEM_PROMPT),
            ("human", USER_PROMPT_TEMPLATE),
        ])
        chain = prompt | llm | StrOutputParser()
    else:
        chain = RunnableLambda(run_stub)

    return chain


def invoke_assistant(chain: Any, query: str, patient_context: Optional[dict] = None) -> str:
    """
    Executa uma consulta no assistente com contexto opcional do paciente.

    Args:
        chain: Chain retornada por build_assistant_chain.
        query: Pergunta do médico.
        patient_context: Dados do paciente para contextualizar (prontuário, exames).

    Returns:
        Resposta do assistente (com explainability se configurado).
    """
    if chain is None:
        return _stub_llm(query, patient_context)
    import json
    patient_context_str = json.dumps(patient_context, ensure_ascii=False, indent=2) if patient_context else ""
    try:
        return chain.invoke({
            "query": query,
            "patient_context": patient_context_str,
            "patient_context_dict": patient_context,
        })
    except Exception:
        return _stub_llm(query, patient_context)
