import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import evaluate
import soundfile as sf
from datasets import Dataset
from transformers import (
    Seq2SeqTrainer,
    Seq2SeqTrainingArguments,
    WhisperForConditionalGeneration,
    WhisperProcessor,
)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Fine-tune a Whisper model on the PoC client dataset."
    )
    parser.add_argument("--train-manifest", required=True, help="Path to train.jsonl")
    parser.add_argument("--validation-manifest", required=True, help="Path to validation.jsonl")
    parser.add_argument("--output-dir", required=True, help="Directory for checkpoints and outputs")
    parser.add_argument("--model-name", default="openai/whisper-small", help="HF Whisper model name")
    parser.add_argument("--language", default="Malay", help="Whisper language setting")
    parser.add_argument("--task", default="transcribe", help="Whisper task setting")
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--learning-rate", type=float, default=1e-5)
    parser.add_argument("--max-duration-seconds", type=float, default=12.0)
    return parser.parse_args()


def load_manifest(path):
    records = []
    with open(path, "r", encoding="utf-8") as infile:
        for line in infile:
            line = line.strip()
            if not line:
                continue
            records.append(json.loads(line))
    return records


def build_dataset(records):
    rows = []
    for record in records:
        rows.append(
            {
                "audio_path": record["audio_path"],
                "sentence": record["text"],
                "duration_ms": record.get("duration_ms", 0),
            }
        )
    return Dataset.from_list(rows)


@dataclass
class DataCollatorSpeechSeq2SeqWithPadding:
    processor: Any

    def __call__(self, features):
        input_features = [
            {"input_features": feature["input_features"]} for feature in features
        ]
        batch = self.processor.feature_extractor.pad(
            input_features,
            return_tensors="pt",
        )

        label_features = [{"input_ids": feature["labels"]} for feature in features]
        labels_batch = self.processor.tokenizer.pad(
            label_features,
            return_tensors="pt",
        )

        labels = labels_batch["input_ids"].masked_fill(
            labels_batch.attention_mask.ne(1),
            -100,
        )

        if (labels[:, 0] == self.processor.tokenizer.bos_token_id).all().cpu().item():
            labels = labels[:, 1:]

        batch["labels"] = labels
        return batch


def main():
    args = parse_args()

    train_records = load_manifest(Path(args.train_manifest).expanduser().resolve())
    validation_records = load_manifest(Path(args.validation_manifest).expanduser().resolve())

    train_records = [
        record
        for record in train_records
        if (record.get("duration_ms", 0) / 1000.0) <= args.max_duration_seconds
    ]
    validation_records = [
        record
        for record in validation_records
        if (record.get("duration_ms", 0) / 1000.0) <= args.max_duration_seconds
    ]

    if not train_records:
        raise ValueError("No training records available after duration filtering.")
    if not validation_records:
        raise ValueError("No validation records available after duration filtering.")

    processor = WhisperProcessor.from_pretrained(
        args.model_name,
        language=args.language,
        task=args.task,
    )
    model = WhisperForConditionalGeneration.from_pretrained(args.model_name)
    model.generation_config.language = args.language
    model.generation_config.task = args.task
    model.generation_config.forced_decoder_ids = None
    model.config.use_cache = False

    train_dataset = build_dataset(train_records)
    validation_dataset = build_dataset(validation_records)

    def prepare_batch(batch):
        audio_array, sampling_rate = sf.read(batch["audio_path"])
        if len(audio_array.shape) > 1:
            audio_array = audio_array.mean(axis=1)
        batch["input_features"] = processor.feature_extractor(
            audio_array,
            sampling_rate=sampling_rate,
        ).input_features[0]
        batch["labels"] = processor.tokenizer(batch["sentence"]).input_ids
        return batch

    train_dataset = train_dataset.map(
        prepare_batch,
        remove_columns=train_dataset.column_names,
    )
    validation_dataset = validation_dataset.map(
        prepare_batch,
        remove_columns=validation_dataset.column_names,
    )

    data_collator = DataCollatorSpeechSeq2SeqWithPadding(processor=processor)
    wer_metric = evaluate.load("wer")
    cer_metric = evaluate.load("cer")

    def compute_metrics(pred):
        pred_ids = pred.predictions
        label_ids = pred.label_ids

        label_ids[label_ids == -100] = processor.tokenizer.pad_token_id
        pred_str = processor.tokenizer.batch_decode(pred_ids, skip_special_tokens=True)
        label_str = processor.tokenizer.batch_decode(label_ids, skip_special_tokens=True)

        return {
            "wer": wer_metric.compute(predictions=pred_str, references=label_str),
            "cer": cer_metric.compute(predictions=pred_str, references=label_str),
        }

    output_dir = Path(args.output_dir).expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    training_args = Seq2SeqTrainingArguments(
        output_dir=str(output_dir),
        per_device_train_batch_size=args.batch_size,
        per_device_eval_batch_size=args.batch_size,
        learning_rate=args.learning_rate,
        warmup_steps=10,
        max_steps=-1,
        num_train_epochs=args.epochs,
        do_train=True,
        do_eval=True,
        eval_steps=100,
        save_steps=100,
        logging_steps=25,
        predict_with_generate=True,
        generation_max_length=128,
        fp16=False,
        gradient_checkpointing=True,
        save_total_limit=2,
        report_to=[],
    )

    trainer = Seq2SeqTrainer(
        args=training_args,
        model=model,
        train_dataset=train_dataset,
        eval_dataset=validation_dataset,
        data_collator=data_collator,
        compute_metrics=compute_metrics,
    )

    trainer.train()
    metrics = trainer.evaluate()

    trainer.save_model(str(output_dir / "best_checkpoint"))
    processor.save_pretrained(str(output_dir / "best_checkpoint"))

    metrics_path = output_dir / "final_metrics.json"
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    print(json.dumps(metrics, indent=2))
    print(f"Best checkpoint saved to {output_dir / 'best_checkpoint'}")


if __name__ == "__main__":
    main()
