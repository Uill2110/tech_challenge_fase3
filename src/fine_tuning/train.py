"""Script de treinamento (fine-tuning) da LLM."""

from pathlib import Path
from typing import Optional, Dict, Any

from config.settings import BASE_MODEL_NAME, MODEL_PATH, DATA_CURATED_PATH
from src.fine_tuning.dataset import prepare_dataset


def run_training(
    base_model: Optional[str] = None,
    output_dir: Optional[Path] = None,
    train_config: Optional[Dict[str, Any]] = None,
) -> Path:
    """
    Executa o fine-tuning do modelo base com os dados preparados (PEFT/QLoRA + Trainer).

    Requer: transformers, peft, datasets, torch. Configure BASE_MODEL_NAME e dados em data/curated.

    Args:
        base_model: Nome do modelo base (HuggingFace). Default: config BASE_MODEL_NAME.
        output_dir: Diretório de saída do modelo fine-tunado. Default: config MODEL_PATH.
        train_config: Hiperparâmetros (epochs, lr, batch_size, etc.).

    Returns:
        Path do diretório onde o modelo foi salvo.
    """
    base_model = base_model or BASE_MODEL_NAME
    output_dir = Path(output_dir or MODEL_PATH)
    output_dir.mkdir(parents=True, exist_ok=True)
    train_config = train_config or {}
    epochs = train_config.get("num_train_epochs", 1)
    per_device_train_batch_size = train_config.get("per_device_train_batch_size", 1)
    learning_rate = train_config.get("learning_rate", 2e-5)

    dataset = prepare_dataset(curated_path=Path(DATA_CURATED_PATH))
    if not dataset:
        raise FileNotFoundError(
            "Nenhum dado curado encontrado. Execute run_preprocessing.py e coloque "
            "curated_for_finetuning.json em data/curated/."
        )

    try:
        from transformers import AutoTokenizer, AutoModelForCausalLM, TrainingArguments, Trainer
        from peft import LoraConfig, get_peft_model, TaskType
        from datasets import Dataset as HfDataset
    except ImportError as e:
        raise ImportError(
            "Fine-tuning requer: pip install transformers peft datasets torch"
        ) from e

    tokenizer = AutoTokenizer.from_pretrained(base_model, trust_remote_code=True)
    model = AutoModelForCausalLM.from_pretrained(
        base_model,
        trust_remote_code=True,
        torch_dtype="auto",
    )

    lora_config = LoraConfig(
        r=train_config.get("lora_r", 8),
        lora_alpha=train_config.get("lora_alpha", 16),
        target_modules=train_config.get("lora_target_modules", ["q_proj", "v_proj"]),
        lora_dropout=0.05,
        bias="none",
        task_type=TaskType.CAUSAL_LM,
    )
    model = get_peft_model(model, lora_config)

    texts = [d["text"] for d in dataset if d.get("text")]
    tokenized = tokenizer(
        texts,
        truncation=True,
        max_length=train_config.get("max_length", 512),
        padding="max_length",
        return_tensors="pt",
    )
    hf_dataset = HfDataset.from_dict({
        "input_ids": tokenized["input_ids"].tolist(),
        "attention_mask": tokenized["attention_mask"].tolist(),
        "labels": tokenized["input_ids"].tolist(),
    })

    training_args = TrainingArguments(
        output_dir=str(output_dir),
        num_train_epochs=epochs,
        per_device_train_batch_size=per_device_train_batch_size,
        learning_rate=learning_rate,
        logging_steps=10,
        save_strategy="epoch",
        fp16=train_config.get("fp16", False),
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=hf_dataset,
        tokenizer=tokenizer,
    )
    trainer.train()
    trainer.save_model(str(output_dir))
    tokenizer.save_pretrained(str(output_dir))

    return output_dir
