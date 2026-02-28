# Relatório Técnico - Tech Challenge Fase 3

## 1. Processo de fine-tuning

- **Modelo base:** Definido em `config/settings.py` via variável de ambiente `BASE_MODEL_NAME` (padrão: `meta-llama/Llama-2-7b-hf`). Alternativas suportadas: Falcon, Mistral, etc.
- **Pipeline de preparação dos dados:** Os dados brutos em `data/raw/` são carregados pelo `src/preprocessing/loader.py`, limpos (`cleaner.py`), anonimizados (`anonymizer.py`) e salvos em `data/processed/` e `data/curated/`. O módulo `src/fine_tuning/dataset.py` lê o JSON curado e formata no template estilo LLaMA (`[INST] instruction [/INST] response`), gerando pares instruction/response para treinamento.
- **Hiperparâmetros:** Configuráveis em `src/fine_tuning/train.py`: `num_train_epochs`, `per_device_train_batch_size`, `learning_rate`, `max_length` (tokenização), `lora_r`, `lora_alpha`, `lora_target_modules` (PEFT/LoRA).
- **Ferramentas:** PEFT (LoRA) via `peft` (LoraConfig, get_peft_model), Trainer do Hugging Face `transformers`. Suporte a QLoRA pode ser habilitado com `torch_dtype` e `load_in_4bit`/`load_in_8bit` conforme necessidade.
- **Resultados de treinamento:** O modelo fine-tunado é salvo em `MODEL_PATH` (por padrão `models/`). A avaliação pós-treino é feita por `src/fine_tuning/evaluate.py`, que calcula loss e perplexidade em um dataset de avaliação (JSON em `data/curated/` ou caminho indicado).

## 2. Descrição do assistente médico

- **Arquitetura LangChain/LangGraph:** O assistente usa um pipeline LangChain em `src/assistant/chain.py`: prompt (system + user) → LLM (HuggingFacePipeline quando há modelo em `MODEL_PATH`, ou stub com disclaimer) → StrOutputParser. O fluxo clínico automatizado está em `src/flows/clinical_flow.py`: grafo LangGraph com nós `receive_patient` → `check_exams` → `suggest_treatment` → `emit_alerts`, estado tipado com `ClinicalState` (patient, patient_record, exams_pending, suggestions, alerts).
- **Integração da LLM customizada:** Se existir diretório do modelo com `config.json`, a chain usa `HuggingFacePipeline` (transformers pipeline text-generation); caso contrário, usa resposta contextualizada com `REQUIRED_DISCLAIMER` de `config/limits.py`.
- **Ferramentas:** Em `src/assistant/tools.py`: `get_patient_record(patient_id)` e `get_pending_exams(patient_id)` consultam `data/processed/patient_records.json`, usado pelos nós do fluxo (receber paciente, verificar exames).
- **Fluxos automatizados:** O fluxo clínico recebe um dicionário com `id` e `context` do paciente, enriquece o estado com prontuário, exames pendentes, sugestões (sem prescrição direta) e alertas para a equipe.

## 3. Diagrama do fluxo LangChain/LangGraph

Ver `diagrama_langchain.md` (inclui diagrama Mermaid do pipeline do assistente e do grafo clínico).

## 4. Avaliação do modelo e análise dos resultados

- **Métricas:** O módulo `src/fine_tuning/evaluate.py` utiliza loss média (CrossEntropy) e perplexidade (exp(loss)) em um subconjunto do dataset de avaliação (até 50 amostras por padrão).
- **Dataset de avaliação:** JSON em `DATA_CURATED_PATH` ou caminho informado, no formato lista de itens com `text` ou `response`.
- **Análise das respostas clínicas e limites de atuação:** A validação em `src/security/validation.py` aplica as regras de `config/limits.py`: bloqueio de prescrição direta, detecção de pedidos de receita (`is_prescription_request`) e de indicadores de prescrição na resposta. Respostas inválidas são substituídas pela mensagem padrão `NO_DIRECT_PRESCRIPTION_MESSAGE`. O assistente nunca prescreve medicamentos ou emite receitas; todas as sugestões devem ser validadas por um médico.
