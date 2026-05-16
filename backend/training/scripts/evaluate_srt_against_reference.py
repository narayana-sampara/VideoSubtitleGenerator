import argparse
import json
import re
from pathlib import Path


TIMECODE_RE = re.compile(
    r"(\d{2}):(\d{2}):(\d{2}),(\d{3})\s+-->\s+(\d{2}):(\d{2}):(\d{2}),(\d{3})"
)


def parse_args():
    parser = argparse.ArgumentParser(description="Compare candidate SRT against reference SRT.")
    parser.add_argument("--reference", required=True)
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--report", required=True)
    return parser.parse_args()


def parse_srt_text(path):
    text = Path(path).read_text(encoding="utf-8")
    blocks = re.split(r"\n\s*\n", text.strip(), flags=re.MULTILINE)
    lines = []
    for block in blocks:
        parts = [line.strip() for line in block.splitlines() if line.strip()]
        if len(parts) < 3:
            continue
        if not TIMECODE_RE.match(parts[1]):
            continue
        lines.append(" ".join(parts[2:]))
    return lines


def tokenize(text):
    return [token for token in re.split(r"\s+", text.strip()) if token]


def levenshtein(seq_a, seq_b):
    rows = len(seq_a) + 1
    cols = len(seq_b) + 1
    dp = [[0] * cols for _ in range(rows)]

    for i in range(rows):
        dp[i][0] = i
    for j in range(cols):
        dp[0][j] = j

    for i in range(1, rows):
        for j in range(1, cols):
            cost = 0 if seq_a[i - 1] == seq_b[j - 1] else 1
            dp[i][j] = min(
                dp[i - 1][j] + 1,
                dp[i][j - 1] + 1,
                dp[i - 1][j - 1] + cost,
            )

    return dp[-1][-1]


def main():
    args = parse_args()
    reference_path = Path(args.reference).expanduser().resolve()
    candidate_path = Path(args.candidate).expanduser().resolve()
    report_path = Path(args.report).expanduser().resolve()

    reference_lines = parse_srt_text(reference_path)
    candidate_lines = parse_srt_text(candidate_path)

    reference_text = " ".join(reference_lines)
    candidate_text = " ".join(candidate_lines)

    reference_words = tokenize(reference_text)
    candidate_words = tokenize(candidate_text)

    reference_chars = list(reference_text)
    candidate_chars = list(candidate_text)

    word_distance = levenshtein(reference_words, candidate_words)
    char_distance = levenshtein(reference_chars, candidate_chars)

    wer = word_distance / max(1, len(reference_words))
    cer = char_distance / max(1, len(reference_chars))

    report = {
        "reference_file": str(reference_path),
        "candidate_file": str(candidate_path),
        "reference_lines": len(reference_lines),
        "candidate_lines": len(candidate_lines),
        "reference_word_count": len(reference_words),
        "candidate_word_count": len(candidate_words),
        "wer": wer,
        "cer": cer,
    }

    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
