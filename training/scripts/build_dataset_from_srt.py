import argparse
import json
import re
import subprocess
from pathlib import Path


TIMECODE_RE = re.compile(
    r"(\d{2}):(\d{2}):(\d{2}),(\d{3})\s+-->\s+(\d{2}):(\d{2}):(\d{2}),(\d{3})"
)


def parse_args():
    parser = argparse.ArgumentParser(description="Build supervised audio/text segments from audio + SRT.")
    parser.add_argument("--audio", required=True, help="Path to extracted wav audio.")
    parser.add_argument("--srt", required=True, help="Path to approved reference SRT.")
    parser.add_argument("--segments-dir", required=True, help="Output directory for cut wav segments.")
    parser.add_argument("--manifest", required=True, help="Output JSONL manifest path.")
    parser.add_argument("--min-duration-ms", type=int, default=700)
    parser.add_argument("--max-duration-ms", type=int, default=12000)
    return parser.parse_args()


def timecode_to_ms(hours, minutes, seconds, millis):
    return (((int(hours) * 60) + int(minutes)) * 60 + int(seconds)) * 1000 + int(millis)


def parse_srt(path):
    text = Path(path).read_text(encoding="utf-8")
    blocks = re.split(r"\n\s*\n", text.strip(), flags=re.MULTILINE)
    entries = []

    for block in blocks:
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if len(lines) < 3:
            continue

        match = TIMECODE_RE.match(lines[1])
        if not match:
            continue

        start_ms = timecode_to_ms(*match.groups()[:4])
        end_ms = timecode_to_ms(*match.groups()[4:])
        subtitle_text = " ".join(lines[2:]).strip()

        entries.append(
            {
                "index": lines[0],
                "start_ms": start_ms,
                "end_ms": end_ms,
                "text": subtitle_text,
            }
        )

    return entries


def cut_audio_segment(audio_path, output_path, start_ms, end_ms):
    start_seconds = start_ms / 1000.0
    duration_seconds = max(0.0, (end_ms - start_ms) / 1000.0)
    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(audio_path),
        "-ss",
        f"{start_seconds:.3f}",
        "-t",
        f"{duration_seconds:.3f}",
        "-ac",
        "1",
        "-ar",
        "16000",
        str(output_path),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    args = parse_args()
    audio_path = Path(args.audio).expanduser().resolve()
    srt_path = Path(args.srt).expanduser().resolve()
    segments_dir = Path(args.segments_dir).expanduser().resolve()
    manifest_path = Path(args.manifest).expanduser().resolve()

    if not audio_path.is_file():
        raise FileNotFoundError(f"Audio not found: {audio_path}")
    if not srt_path.is_file():
        raise FileNotFoundError(f"SRT not found: {srt_path}")

    segments_dir.mkdir(parents=True, exist_ok=True)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)

    entries = parse_srt(srt_path)
    kept = 0
    skipped = 0

    with manifest_path.open("w", encoding="utf-8") as manifest_file:
        for position, entry in enumerate(entries, start=1):
            duration_ms = entry["end_ms"] - entry["start_ms"]
            text = " ".join(entry["text"].split())

            if not text or duration_ms < args.min_duration_ms or duration_ms > args.max_duration_ms:
                skipped += 1
                continue

            segment_filename = f"{position:04d}.wav"
            segment_path = segments_dir / segment_filename
            cut_audio_segment(audio_path, segment_path, entry["start_ms"], entry["end_ms"])

            record = {
                "audio_path": str(segment_path),
                "text": text,
                "start_ms": entry["start_ms"],
                "end_ms": entry["end_ms"],
                "duration_ms": duration_ms,
                "source_srt": str(srt_path),
            }
            manifest_file.write(json.dumps(record, ensure_ascii=False) + "\n")
            kept += 1

    print(f"Manifest written to {manifest_path}")
    print(f"Segments kept: {kept}")
    print(f"Segments skipped: {skipped}")


if __name__ == "__main__":
    main()
