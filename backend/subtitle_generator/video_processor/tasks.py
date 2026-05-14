from celery import shared_task
from .models import SupportedLanguage, UsageLog, UserSubscription, Video
import ffmpeg
import os
import ssl
import warnings
from django.core.files.base import ContentFile
from django.conf import settings
import datetime
import logging
from django.utils.text import slugify
from django.utils import timezone
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

logger = logging.getLogger(__name__)
ssl._create_default_https_context = ssl._create_unverified_context

warnings.filterwarnings(
    "ignore",
    message=r"Using `TRANSFORMERS_CACHE` is deprecated.*",
    category=FutureWarning,
)
warnings.filterwarnings(
    "ignore",
    message=r".*speechbrain\.pretrained.*deprecated.*",
    category=UserWarning,
)
warnings.filterwarnings(
    "ignore",
    message=r".*torchaudio\._backend\.(set_audio_backend|get_audio_backend).*deprecated.*",
    category=UserWarning,
)
warnings.filterwarnings(
    "ignore",
    message=r".*torchaudio\.backend\.common\.AudioMetaData.*moved.*",
    category=UserWarning,
)

model = None
device = "cpu"
MAX_SUBTITLE_DURATION = 8.0
MAX_CHARS_PER_LINE = 34
MAX_SUBTITLE_LINES = 2
PAUSE_GAP_SECONDS = 0.70
MIN_SUBTITLE_DURATION = 1.0
START_SHIFT_SECONDS = 0.04
END_PAD_SECONDS = 0.12
MIN_CUE_GAP_SECONDS = 0.12
MERGEABLE_GAP_SECONDS = 0.45
SHORT_CUE_DURATION_SECONDS = 1.35
ASR_OPTIONS = {
    "max_new_tokens": None,
    "clip_timestamps": "0",
    "hallucination_silence_threshold": None,
    "hotwords": None,
}


def get_model_source():
    return os.environ.get("WHISPER_MODEL_NAME") or os.environ.get(
        "WHISPER_MODEL_PATH",
        "/models/faster-whisper-large-v3",
    )


def resolve_language_code(language_code):
    if not language_code or language_code == "auto":
        return None

    language = SupportedLanguage.objects.filter(code=language_code, is_active=True).first()
    if language:
        return language.whisper_code or language.code

    return language_code


def record_usage(video, action, processing_seconds=0):
    try:
        subscription = None
        if video.user_id:
            subscription, _ = UserSubscription.objects.get_or_create(user=video.user)

        language = SupportedLanguage.objects.filter(code=video.language).first()
        UsageLog.objects.create(
            user=video.user,
            subscription=subscription,
            video=video,
            language=language,
            language_code=video.language,
            action=action,
            processing_seconds=max(0, int(processing_seconds or 0)),
        )
    except Exception:
        logger.exception("Failed to record usage event for video %s", video.id)


def get_elapsed_processing_seconds(video):
    if not video.processing_started_at:
        return 0

    finished_at = video.processed_at or timezone.now()
    return max(0, int((finished_at - video.processing_started_at).total_seconds()))


def normalize_subtitle_text(text):
    return " ".join(text.split())


def split_text_into_lines(text):
    words = text.split()
    if not words:
        return []

    lines = []
    current_line = words[0]

    for word in words[1:]:
        candidate = f"{current_line} {word}"
        if len(candidate) <= MAX_CHARS_PER_LINE:
            current_line = candidate
            continue

        lines.append(current_line)
        current_line = word

        if len(lines) >= MAX_SUBTITLE_LINES:
            return None

    lines.append(current_line)
    if len(lines) > MAX_SUBTITLE_LINES:
        return None

    return lines


def is_short_call_segment(text):
    normalized = normalize_subtitle_text(text).replace("\n", " ").strip()
    tokens = [token.strip(".,!?-\"'") for token in normalized.split() if token.strip(".,!?-\"'")]
    if not tokens:
        return False
    if len(tokens) <= 2:
        return True
    lowered = [token.lower() for token in tokens]
    return len(set(lowered)) == 1


def ends_with_hard_boundary(text):
    normalized = normalize_subtitle_text(text)
    return normalized.endswith((".", "?", "!"))


def starts_with_dialogue_marker(text):
    normalized = normalize_subtitle_text(text)
    return normalized.startswith(("-", "—"))


def merge_adjacent_segments(segments):
    if not segments:
        return segments

    merged = [segments[0].copy()]

    for segment in segments[1:]:
        current = merged[1-1]
        previous = merged[-1]
        gap = segment["start"] - previous["end"]
        previous_text = normalize_subtitle_text(previous["text"])
        current_text = normalize_subtitle_text(segment["text"])
        combined_text = f"{previous_text} {current_text}".strip()
        combined_duration = segment["end"] - previous["start"]
        previous_is_call = is_short_call_segment(previous["text"])
        current_is_call = is_short_call_segment(segment["text"])
        both_are_calls = previous_is_call and current_is_call

        should_merge = (
            gap <= MERGEABLE_GAP_SECONDS
            and combined_duration <= MAX_SUBTITLE_DURATION
            and split_text_into_lines(combined_text) is not None
            and (
                both_are_calls
            )
        )

        if (
            not should_merge
            and both_are_calls
            and gap <= 0.65
            and combined_duration <= 4.5
            and split_text_into_lines(combined_text) is not None
        ):
            should_merge = True

        if (
            not should_merge
            and gap <= 0.12
            and not ends_with_hard_boundary(previous["text"])
            and not starts_with_dialogue_marker(current["text"])
            and not previous_is_call
            and not current_is_call
            and (
                (previous["end"] - previous["start"]) <= SHORT_CUE_DURATION_SECONDS
                or (segment["end"] - segment["start"]) <= SHORT_CUE_DURATION_SECONDS
            )
            and combined_duration <= 3.8
            and split_text_into_lines(combined_text) is not None
        ):
            should_merge = True

        if should_merge:
            previous["end"] = segment["end"]
            previous["text"] = "\n".join(split_text_into_lines(combined_text))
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
            return

        adjusted_start = max(0.0, start_time + START_SHIFT_SECONDS)
        if previous_segment_end is not None:
            adjusted_start = max(adjusted_start, previous_segment_end + MIN_CUE_GAP_SECONDS)
        adjusted_end = max(adjusted_start + MIN_SUBTITLE_DURATION, end_time + END_PAD_SECONDS)
        adjusted_end = min(adjusted_end, adjusted_start + MAX_SUBTITLE_DURATION)

        segment_text = normalize_subtitle_text(" ".join(current_words).strip())
        lines = split_text_into_lines(segment_text)
        if not lines:
            current_words = []
            start_time = None
            last_end = None
            return
        if lines is None:
            current_words = current_words[:-1]
            if not current_words or last_end is None:
                current_words = []
                start_time = None
                last_end = None
                return
            flush_segment(last_end)
            return

        segments.append({
            "start": adjusted_start,
            "end": adjusted_end,
            "text": "\n".join(lines),
        })

        previous_segment_end = adjusted_end
        current_words = []
        start_time = None
        last_end = None

    for w in words:
        word = (w.get("word") or w.get("text") or "").strip()
        start = w.get("start")
        end = w.get("end")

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
        candidate_lines = split_text_into_lines(candidate_text)
        exceeds_limits = (
            candidate_lines is None
            or candidate_duration > MAX_SUBTITLE_DURATION
        )

        if current_words and exceeds_limits:
            flush_segment(last_end)
            start_time = start
            candidate_words = [word]
            candidate_text = word

        current_words = candidate_words
        last_end = end

        if word.endswith((".", "?", "!")) and (end - start_time) >= MIN_SUBTITLE_DURATION:
            flush_segment(end)

    flush_segment(last_end)
    return merge_adjacent_segments(segments)


def load_whisperx_model(whisperx, model_source, compute_type):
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
            asr_options=ASR_OPTIONS,
        )
    finally:
        FasterWhisperModel.__init__ = original_init


def escape_subtitle_path(path):
    escaped = os.path.abspath(path).replace("\\", "/")
    escaped = escaped.replace(":", r"\:")
    escaped = escaped.replace(",", r"\,")
    escaped = escaped.replace("'", r"\'")
    escaped = escaped.replace("[", r"\[")
    escaped = escaped.replace("]", r"\]")
    return escaped


def get_model():
    global model

    if model is not None:
        return model

    import whisperx

    model_source = get_model_source()
    logger.info(f"Loading Whisper model from: {model_source}")
    model = load_whisperx_model(whisperx, model_source, "float32")
    logger.info("Whisper model loaded successfully")
    return model


def publish_video_progress(video, progress, status=None, error_message=None):
    if status is not None:
        video.status = status
    video.progress = progress
    if error_message is not None:
        video.error_message = error_message

    update_fields = ["progress"]
    if status is not None:
        update_fields.append("status")
    if error_message is not None:
        update_fields.append("error_message")
    video.save(update_fields=update_fields)

    channel_layer = get_channel_layer()
    if not channel_layer:
        return

    async_to_sync(channel_layer.group_send)(
        f"video_{video.id}",
        {
            "type": "video.progress",
            "payload": {
                "id": str(video.id),
                "status": video.status,
                "progress": video.progress,
                "error_message": video.error_message,
                "processed_video_url": video.processed_video.url if video.processed_video else None,
            },
        },
    )


# -----------------------------------
# Format time for SRT
# -----------------------------------
def format_time(seconds):

    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds - int(seconds)) * 1000)

    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"


# -----------------------------------
# Main Celery Task
# -----------------------------------
@shared_task
def process_video_task(video_id):
    import whisperx
    whisper_model = get_model()

    logger.info(f"Starting processing for video {video_id}")

    video = Video.objects.get(id=video_id)

    video.processing_started_at = timezone.now()
    video.error_message = ""
    video.progress = 0
    video.save(update_fields=["processing_started_at", "error_message", "progress"])
    publish_video_progress(video, 0, status="processing", error_message="")
    record_usage(video, UsageLog.ACTION_PROCESSING_STARTED)

    try:

        # -----------------------------------
        # STEP 1 Extract audio
        # -----------------------------------
        logger.info("Extracting audio")

        audio_folder = os.path.join(settings.MEDIA_ROOT, "audio")
        os.makedirs(audio_folder, exist_ok=True)

        audio_path = os.path.join(audio_folder, f"{video.id}.wav")

        (
            ffmpeg
            .input(video.original_video.path)
            .output(audio_path, ac=1, ar=16000)
            .run(overwrite_output=True)
        )

        logger.info(f"Audio extracted to {audio_path}")
        publish_video_progress(video, 20)

        # -----------------------------------
        # STEP 2 Whisper transcription
        # -----------------------------------
        logger.info("Running Whisper transcription")

        transcribe_kwargs = {}
        transcription_language = resolve_language_code(video.language)
        if transcription_language:
            transcribe_kwargs["language"] = transcription_language
        result = whisper_model.transcribe(audio_path, **transcribe_kwargs)

        detected_language = result["language"]
        if detected_language and detected_language != video.language:
            video.language = detected_language
            video.languages = [detected_language]
            video.save(update_fields=["language", "languages"])

        logger.info(f"Detected language: {detected_language}")
        logger.info(f"Raw transcript segments: {len(result.get('segments', []))}")
        for index, segment in enumerate(result.get("segments", [])[:10], start=1):
            logger.info(
                "Transcript %s: [%.2f -> %.2f] %s",
                index,
                segment.get("start", 0.0),
                segment.get("end", 0.0),
                (segment.get("text") or "").strip(),
            )
        publish_video_progress(video, 50)

        # -----------------------------------
        # STEP 3 Alignment (WhisperX)
        # -----------------------------------
        logger.info("Loading alignment model")

        model_a, metadata = whisperx.load_align_model(
            language_code=detected_language,
            device=device,
            model_name="WAV2VEC2_ASR_LARGE_LV60K_960H",
            model_dir="/code/huggingface_cache"
        )

        logger.info("Running word alignment")

        aligned = whisperx.align(
            result["segments"],
            model_a,
            metadata,
            audio_path,
            device
        )

        words = aligned["word_segments"]
        publish_video_progress(video, 75)

        logger.info(f"Total words detected: {len(words)}")
        for index, word in enumerate(words[:20], start=1):
            logger.info(
                "Word %s: [%.2f -> %.2f] %s",
                index,
                word.get("start", 0.0) or 0.0,
                word.get("end", 0.0) or 0.0,
                (word.get("word") or word.get("text") or "").strip(),
            )

        # -----------------------------------
        # STEP 4 Subtitle segmentation rules
        # -----------------------------------
        logger.info("Generating subtitle segments")

        subtitle_segments = build_subtitle_segments(words)

        logger.info(f"Generated {len(subtitle_segments)} subtitle segments")
        for index, segment in enumerate(subtitle_segments[:10], start=1):
            logger.info(
                "Subtitle %s: [%.2f -> %.2f] %s",
                index,
                segment["start"],
                segment["end"],
                segment["text"],
            )

        # -----------------------------------
        # STEP 5 Write SRT file
        # -----------------------------------
        logger.info("Writing SRT file")

        subtitle_folder = os.path.join(settings.MEDIA_ROOT, "subtitles")
        os.makedirs(subtitle_folder, exist_ok=True)

        safe_title = slugify(video.title) or str(video.id)
        srt_path = os.path.join(subtitle_folder, f"{safe_title}_{detected_language}.srt")

        with open(srt_path, "w", encoding="utf-8") as srt_file:
            for i, segment in enumerate(subtitle_segments, start=1):
                srt_file.write(f"{i}\n")
                srt_file.write(
                    f"{format_time(segment['start'])} --> {format_time(segment['end'])}\n"
                )
                srt_file.write(f"{segment['text']}\n\n")

        logger.info(f"SRT file written to {srt_path}")

        # -----------------------------------
        # STEP 6 Burn subtitles into video
        # -----------------------------------
        logger.info("Burning subtitles into video")

        processed_folder = os.path.join(settings.MEDIA_ROOT, "processed")
        os.makedirs(processed_folder, exist_ok=True)

        output_path = os.path.join(processed_folder, f"{safe_title}_subtitled.mp4")
        if not os.path.isfile(srt_path):
            raise FileNotFoundError(f"SRT file missing before burn-in: {srt_path}")

        subtitle_filter_path = escape_subtitle_path(srt_path)

        ffmpeg.input(video.original_video.path).output(
            output_path,
            vf=f"subtitles=filename='{subtitle_filter_path}'",
            vcodec="libx264",
            acodec="aac"
        ).run(overwrite_output=True)

        logger.info(f"Processed video saved to {output_path}")
        publish_video_progress(video, 95)

        # -----------------------------------
        # STEP 7 Save subtitle model
        # -----------------------------------
        logger.info("Saving subtitle record")

        with open(srt_path, "rb") as srt_file:
            subtitle_content = ContentFile(srt_file.read())
            subtitle_name = os.path.basename(srt_path)

            subtitle_obj = video.subtitles.create(language=detected_language)
            subtitle_obj.srt_file.save(subtitle_name, subtitle_content, save=True)

        # -----------------------------------
        # STEP 8 Attach processed video to model
        # -----------------------------------
        with open(output_path, "rb") as out_file:
            video.processed_video.save(os.path.basename(output_path), ContentFile(out_file.read()), save=False)

        video.processed_at = timezone.now()
        video.error_message = ""
        video.save(update_fields=["processed_video", "processed_at", "error_message"])
        record_usage(
            video,
            UsageLog.ACTION_PROCESSING_COMPLETED,
            processing_seconds=get_elapsed_processing_seconds(video),
        )
        publish_video_progress(video, 100, status="complete", error_message="")

        logger.info(f"Video {video_id} completed successfully")

    except Exception as exc:
        logger.exception(f"Processing failed: {exc}")
        record_usage(
            video,
            UsageLog.ACTION_PROCESSING_FAILED,
            processing_seconds=get_elapsed_processing_seconds(video),
        )
        publish_video_progress(video, 100, status="failed", error_message=str(exc))
        raise
