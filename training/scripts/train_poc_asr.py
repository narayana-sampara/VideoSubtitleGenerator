import argparse
import json
from pathlib import Path


def parse_args():
    parser = argparse.ArgumentParser(description="Prepare PoC ASR fine-tuning inputs from manifest.")
    parser.add_argument("--manifest", required=True, help="JSONL manifest created from approved SRT.")
    parser.add_argument("--output-dir", required=True, help="Directory for PoC training prep outputs.")
    parser.add_argument("--validation-split", type=float, default=0.2)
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


def main():
    args = parse_args()
    manifest_path = Path(args.manifest).expanduser().resolve()
    output_dir = Path(args.output_dir).expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    records = load_manifest(manifest_path)
    if not records:
        raise ValueError("Manifest is empty. Build the dataset first.")

    split_index = max(1, int(len(records) * (1 - args.validation_split)))
    train_records = records[:split_index]
    validation_records = records[split_index:]

    summary = {
        "manifest": str(manifest_path),
        "total_records": len(records),
        "train_records": len(train_records),
        "validation_records": len(validation_records),
        "avg_duration_ms": sum(record["duration_ms"] for record in records) / len(records),
        "note": (
            "This PoC script prepares training-ready splits and validates the dataset. "
            "A full fine-tuning implementation should be selected after agreeing the model family."
        ),
    }

    (output_dir / "train.jsonl").write_text(
        "\n".join(json.dumps(record, ensure_ascii=False) for record in train_records) + ("\n" if train_records else ""),
        encoding="utf-8",
    )
    (output_dir / "validation.jsonl").write_text(
        "\n".join(json.dumps(record, ensure_ascii=False) for record in validation_records) + ("\n" if validation_records else ""),
        encoding="utf-8",
    )
    (output_dir / "training_readiness.json").write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8",
    )

    print(json.dumps(summary, indent=2))
    print("\nNext step: choose the ASR training path and run fine-tuning on train.jsonl / validation.jsonl.")


if __name__ == "__main__":
    main()
