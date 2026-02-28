# Tech Challenge IADT - Fase 3

Assistente virtual médico: fine-tuning de LLM com dados médicos internos, integração LangChain/LangGraph, segurança e validação.

## Requisitos

- Python 3.10+
- Ambiente virtual recomendado (`venv` ou `conda`)

## Instalação

1. Clone o repositório e entre na pasta do projeto:
   ```bash
   cd tech_challenge_fase3
   ```

2. Crie e ative um ambiente virtual:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate   # Windows
   # source .venv/bin/activate  # Linux/macOS
   ```

3. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

4. Configure as variáveis de ambiente:
   - Copie `.env.example` para `.env` e ajuste os valores.
   - Principais variáveis: `DATA_RAW_PATH`, `DATA_PROCESSED_PATH`, `DATA_CURATED_PATH`, `MODEL_PATH`, `LOG_DIR`, `BASE_MODEL_NAME`.
   ```bash
   copy .env.example .env   # Windows
   # cp .env.example .env   # Linux/macOS
   ```

## Estrutura do projeto

- **config/** – Configurações (`settings.py`, `limits.py` para limites de atuação do assistente).
- **data/** – `raw/` (dados brutos), `processed/` (após preprocessing), `curated/` (dataset para fine-tuning), `synthetic/` (exemplo de dados sintéticos).
- **src/preprocessing/** – Carregamento, limpeza e anonimização.
- **src/fine_tuning/** – Preparação do dataset, treinamento e avaliação da LLM.
- **src/assistant/** – Pipeline LangChain (chain, tools, prompts).
- **src/flows/** – Fluxos LangGraph (clínico: exames, alertas, sugestões).
- **src/security/** – Validação (ex.: nunca prescrever direto) e explainability.
- **src/logging_audit/** – Logging para auditoria.
- **scripts/** – Scripts executáveis.
- **docs/** – Relatório técnico e diagrama do fluxo.
- **tests/** – Testes unitários.

## Como executar

**Importante:** execute os comandos a partir da raiz do projeto (`tech_challenge_fase3`), para que `config` e `src` sejam encontrados.

### 1. Preprocessing

Coloque os dados brutos (protocolos, FAQ, laudos) em `data/raw/` e execute:

```bash
python scripts/run_preprocessing.py
```

Saída: dados processados e curados em `data/processed/` e `data/curated/`.

### 2. Fine-tuning

Com os dados curados em `data/curated/`:

```bash
python scripts/run_fine_tuning.py
```

O modelo fine-tunado será salvo em `models/` (ou em `MODEL_PATH` definido no `.env`).

### 3. Assistente (demo)

Demonstra o pipeline do assistente com uma pergunta de exemplo, validação e logging:

```bash
python scripts/run_assistant.py
```

### 4. Fluxo automatizado (demo)

Executa o fluxo LangGraph com informações de um paciente (exames, alertas):

```bash
python scripts/run_flow_demo.py
```

## Testes

Na raiz do projeto:

```bash
python -m pytest tests/ -v
```

## Limites de atuação e segurança

- O assistente **nunca** prescreve medicamentos ou emite receitas diretamente; sugestões devem ser validadas por um médico.
- Regras e mensagens padrão estão em `config/limits.py` e são aplicadas em `src/security/validation.py`.
- Logs de auditoria ficam em `logs/audit.log`.

## Relatório técnico e diagrama

- `docs/relatorio_tecnico.md` – Processo de fine-tuning, descrição do assistente, avaliação do modelo.
- `docs/diagrama_langchain.md` – Diagrama do fluxo LangChain/LangGraph.

## Datasets sugeridos

- [PubMedQA](https://pubmedqa.github.io/) – Perguntas e respostas clínicas.
- [MedQuAD](https://github.com/abachaa/MedQuAD) – Perguntas e respostas sobre saúde.

## Licença

Conforme regulamento do Tech Challenge IADT.
