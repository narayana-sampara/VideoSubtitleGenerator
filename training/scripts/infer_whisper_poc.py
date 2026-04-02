import argparse
import json
from pathlib import Path

import soundfile as sf
import torch
from transformers import WhisperForConditionalGeneration, WhisperProcessor


def load_manifest(path: str):
    records = []
    with open(path, "r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            records.append(json.loads(line))
    return records


def normalize_text(text: str) -> str:
    return " ".join((text or "").strip().split())


def main():
    parser = argparse.ArgumentParser(description="Run inference with a fine-tuned Whisper checkpoint on manifest samples.")
    parser.add_argument("--manifest", required=True, help="Path to validation/train manifest JSONL")
    parser.add_argument("--model-path", required=True, help="HF Whisper checkpoint directory")
    parser.add_argument("--num-samples", type=int, default=10, help="How many records to evaluate")
    parser.add_argument("--offset", type=int, default=0, help="Start index within manifest")
    parser.add_argument("--report", default=None, help="Optional JSON report output path")
    args = parser.parse_args()

    manifest = load_manifest(args.manifest)
    sample_records = manifest[args.offset: args.offset + args.num_samples]

    device = "cuda" if torch.cuda.is_available() else "cpu"
    dtype = torch.float16 if device == "cuda" else torch.float32

    processor = WhisperProcessor.from_pretrained(args.model_path)
    model = WhisperForConditionalGeneration.from_pretrained(args.model_path, torch_dtype=dtype)
    model.to(device)
    model.eval()

    results = []
    for index, record in enumerate(sample_records, start=args.offset + 1):
        audio, sample_rate = sf.read(record["audio_path"])
        if getattr(audio, "ndim", 1) > 1:
            audio = audio.mean(axis=1)

        inputs = processor(
            audio,
            sampling_rate=sample_rate,
            return_tensors="pt",
        )
        input_features = inputs.input_features.to(device=device, dtype=dtype)

        with torch.no_grad():
            predicted_ids = model.generate(input_features)

        prediction = processor.batch_decode(predicted_ids, skip_special_tokens=True)[0]
        result = {
            "index": index,
            "audio_path": record["audio_path"],
            "reference": normalize_text(record.get("sentence", record.get("text", ""))),
            "prediction": normalize_text(prediction),
        }
        results.append(result)
        print(f"Sample {index}")
        print(f"Reference : {result['reference']}")
        print(f"Prediction: {result['prediction']}")
        print()

    if args.report:
        report_path = Path(args.report)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        with open(report_path, "w", encoding="utf-8") as handle:
            json.dump(results, handle, ensure_ascii=False, indent=2)
        print(f"Saved report to {report_path}")


if __name__ == "__main__":
    main()
