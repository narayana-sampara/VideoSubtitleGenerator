import argparse
import os
import ssl
from pathlib import Path

import ffmpeg

MAX_SUBTITLE_DURATION = 5.5
MAX_SUBTITLE_WORDS = 10
MAX_SUBTITLE_CHARS = 44
PAUSE_GAP_SECONDS = 0.70
MIN_SUBTITLE_DURATION = 1.0
START_SHIFT_SECONDS = 0.04
END_PAD_SECONDS = 0.12
MIN_CUE_GAP_SECONDS = 0.03
MERGEABLE_GAP_SECONDS = 0.18
MERGEABLE_DURATION_SECONDS = 1.35
DEFAULT_ALIGN_MODEL = "WAV2VEC2_ASR_LARGE_LV60K_960H"


def parse_args():
    parser = argparse.ArgumentParser(
        description="Generate an SRT file from a video using WhisperX alignment."
    )
    parser.add_argument("video", help="Path to the input video file.")
    parser.add_argument(
        "--model",
        default="medium",
        help="Whisper model name or local faster-whisper model path.",
    )
    parser.add_argument(
        "--output-dir",
        default="output",
        help="Directory where audio and SRT outputs will be written.",
    )
    parser.add_argument(
        "--language",
        default=None,
        help="Optional language code. If omitted, WhisperX will detect language.",
    )
    parser.add_argument(
        "--device",
        default="cpu",
        help="Inference device, for example cpu or cuda.",
    )
    parser.add_argument(
        "--compute-type",
        default="float32",
        help="Whisper compute type, for example float32, float16, int8.",
    )
    parser.add_argument(
        "--align-model",
        default=DEFAULT_ALIGN_MODEL,
        help="Alignment model name passed to whisperx.load_align_model.",
    )
    parser.add_argument(
        "--hf-cache-dir",
        default=None,
        help="Optional Hugging Face cache/model directory.",
    )
    parser.add_argument(
        "--insecure-ssl",
        action="store_true",
        help="Disable SSL verification for environments with self-signed chains.",
    )
    return parser.parse_args()


def format_time(seconds):
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds - int(seconds)) * 1000)
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"


def wrap_subtitle_text(text):
    words = text.split()
    if len(words) < 6 or len(text) < 28:
        return text

    best_text = text
    best_score = None

    for index in range(1, len(words)):
        first_line = " ".join(words[:index])
        second_line = " ".join(words[index:])
        if not first_line or not second_line:
            continue

        score = abs(len(first_line) - len(second_line))
        if best_score is None or score < best_score:
            best_score = score
            best_text = f"{first_line}\n{second_line}"

    return best_text


def merge_short_segments(segments):
    if not segments:
        return segments

    merged = [segments[0].copy()]

    for segment in segments[1:]:
        previous = merged[-1]
        previous_word_count = len(previous["text"].replace("\n", " ").split())
        current_word_count = len(segment["text"].replace("\n", " ").split())
        gap = segment["start"] - previous["end"]
        combined_text = f"{previous['text'].replace(chr(10), ' ')} {segment['text'].replace(chr(10), ' ')}".strip()
        combined_duration = segment["end"] - previous["start"]

        should_merge = (
            gap <= MERGEABLE_GAP_SECONDS
            and combined_duration <= MAX_SUBTITLE_DURATION
            and len(combined_text) <= MAX_SUBTITLE_CHARS
            and (previous_word_count + current_word_count) <= MAX_SUBTITLE_WORDS
            and (
                previous_word_count <= 2
                or current_word_count <= 2
                or (previous["end"] - previous["start"]) <= MERGEABLE_DURATION_SECONDS
                or (segment["end"] - segment["start"]) <= MERGEABLE_DURATION_SECONDS
            )
        )

        if should_merge:
            previous["end"] = segment["end"]
            previous["text"] = combined_text
            if len(previous["text"]) > 28:
                previous["text"] = wrap_subtitle_text(previous["text"])
        else:
            merged.append(segment.copy())

    return merged


def build_subtitle_segments(words):
    segments = []
    current_words = []
    start_time = None
    last_end = None
    previous_segment_end = None

    def flush_segment(end_time):
        nonlocal current_words, start_time, last_end, previous_segment_end

        if not current_words or start_time is None or end_time is None:
            current_words = []
            start_time = None
            last_end = None
            return

        adjusted_start = max(0.0, start_time + START_SHIFT_SECONDS)
        if previous_segment_end is not None:
            adjusted_start = max(adjusted_start, previous_segment_end + MIN_CUE_GAP_SECONDS)
        adjusted_end = max(adjusted_start + MIN_SUBTITLE_DURATION, end_time + END_PAD_SECONDS)
        adjusted_end = min(adjusted_end, adjusted_start + MAX_SUBTITLE_DURATION)

        segment_text = " ".join(current_words).strip()
        if len(segment_text) > 24:
            segment_text = wrap_subtitle_text(segment_text)

        segments.append(
            {
                "start": adjusted_start,
                "end": adjusted_end,
                "text": segment_text,
            }
        )

        previous_segment_end = adjusted_end
        current_words = []
        start_time = None
        last_end = None

    for word_info in words:
        word = (word_info.get("word") or word_info.get("text") or "").strip()
        start = word_info.get("start")
        end = word_info.get("end")

        if not word or start is None or end is None:
            continue

        if start_time is None:
            start_time = start

        if last_end is not None and start - last_end > PAUSE_GAP_SECONDS:
            flush_segment(last_end)
            start_time = start

        candidate_words = current_words + [word]
        candidate_text = " ".join(candidate_words)
        candidate_duration = end - start_time
        exceeds_limits = (
            len(candidate_words) > MAX_SUBTITLE_WORDS
            or len(candidate_text) > MAX_SUBTITLE_CHARS
            or candidate_duration > MAX_SUBTITLE_DURATION
        )

        if current_words and exceeds_limits:
            flush_segment(last_end)
            start_time = start
            candidate_words = [word]

        current_words = candidate_words
        last_end = end

        if word.endswith((".", "?", "!")) and (end - start_time) >= MIN_SUBTITLE_DURATION:
            flush_segment(end)

    flush_segment(last_end)
    return merge_short_segments(segments)


def extract_audio(video_path, audio_path):
    (
        ffmpeg.input(str(video_path))
        .output(str(audio_path), ac=1, ar=16000)
        .run(overwrite_output=True)
    )


def write_srt(segments, srt_path):
    with open(srt_path, "w", encoding="utf-8") as srt_file:
        for index, segment in enumerate(segments, start=1):
            srt_file.write(f"{index}\n")
            srt_file.write(f"{format_time(segment['start'])} --> {format_time(segment['end'])}\n")
            srt_file.write(f"{segment['text']}\n\n")


def load_whisperx_model(whisperx, model_source, device, compute_type, language, asr_options):
    from faster_whisper import WhisperModel as FasterWhisperModel

    original_init = FasterWhisperModel.__init__

    def patched_init(self, *args, **kwargs):
        kwargs.pop("use_auth_token", None)
        return original_init(self, *args, **kwargs)

    FasterWhisperModel.__init__ = patched_init
    try:
        return whisperx.load_model(
            model_source,
            device,
            compute_type=compute_type,
            language=language,
            asr_options=asr_options,
        )
    finally:
        FasterWhisperModel.__init__ = original_init


def main():
    args = parse_args()

    if args.insecure_ssl:
        ssl._create_default_https_context = ssl._create_unverified_context

    import whisperx

    video_path = Path(args.video).expanduser().resolve()
    if not video_path.is_file():
        raise FileNotFoundError(f"Video not found: {video_path}")

    output_dir = Path(args.output_dir).expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    stem = video_path.stem
    audio_path = output_dir / f"{stem}.wav"

    print(f"Extracting audio from {video_path}")
    extract_audio(video_path, audio_path)

    asr_options = {
        "max_new_tokens": None,
        "clip_timestamps": "0",
        "hallucination_silence_threshold": None,
        "hotwords": None,
    }

    print(f"Loading Whisper model: {args.model}")
    whisper_model = load_whisperx_model(
        whisperx,
        args.model,
        args.device,
        args.compute_type,
        args.language,
        asr_options,
    )

    print("Running transcription")
    result = whisper_model.transcribe(str(audio_path))
    detected_language = args.language or result["language"]
    print(f"Detected language: {detected_language}")

    print("Loading alignment model")
    align_kwargs = {
        "language_code": detected_language,
        "device": args.device,
        "model_name": args.align_model,
    }
    if args.hf_cache_dir:
        align_kwargs["model_dir"] = args.hf_cache_dir
    model_a, metadata = whisperx.load_align_model(**align_kwargs)

    print("Running alignment")
    aligned = whisperx.align(
        result["segments"],
        model_a,
        metadata,
        str(audio_path),
        args.device,
    )

    words = aligned["word_segments"]
    segments = build_subtitle_segments(words)

    srt_path = output_dir / f"{stem}_{detected_language}.srt"
    write_srt(segments, srt_path)

    print(f"SRT written to {srt_path}")


if __name__ == "__main__":
    main()
