# Diagrama do fluxo LangChain/LangGraph

## Fluxo do assistente (pipeline LangChain)

- **Entrada:** pergunta do médico + contexto do paciente (opcional).
- **Etapas:** recuperação de contexto (prontuário) → prompt com SYSTEM_PROMPT + contexto → LLM customizada → validação (segurança) → explainability (fontes) → resposta.
- **Saída:** resposta contextualizada + fontes + disclaimer de validação.

## Fluxo clínico automatizado (LangGraph)

- **Nós:** `node_receive_patient` → `node_check_exams` → `node_suggest_treatment` → `node_emit_alerts`.
- **Entrada:** informações do paciente (id, contexto).
- **Saída:** estado com exames pendentes, sugestões e alertas para a equipe.

---

## Diagrama Mermaid

### Pipeline do assistente (LangChain)

```mermaid
flowchart LR
    A[Pergunta + Contexto] --> B[Prompt System+User]
    B --> C[LLM]
    C --> D[Validação]
    D --> E[Explainability]
    E --> F[Resposta + Disclaimer]
```

### Grafo clínico (LangGraph)

```mermaid
flowchart LR
    START --> receive_patient
    receive_patient --> check_exams
    check_exams --> suggest_treatment
    suggest_treatment --> emit_alerts
    emit_alerts --> END
```

### Detalhamento dos nós

```mermaid
flowchart TB
    subgraph receive_patient["receive_patient"]
        RP[Recebe patient_id/contexto]
        RP --> PR[Carrega patient_record]
    end
    subgraph check_exams["check_exams"]
        CE[Consulta exames pendentes]
    end
    subgraph suggest_treatment["suggest_treatment"]
        ST[Sugestões sem prescrição direta]
    end
    subgraph emit_alerts["emit_alerts"]
        EA[Alertas para equipe]
    end
    receive_patient --> check_exams --> suggest_treatment --> emit_alerts
```
