from celery import shared_task
from celery.signals import worker_process_init
from .models import Video, Subtitle
import whisper
from deep_translator import GoogleTranslator
import ffmpeg
import os
from django.core.files.base import ContentFile
from django.conf import settings
import datetime
import ssl
import logging
from django.utils.text import slugify


logger = logging.getLogger(__name__)

# --- SSL Fix for Corporate Proxies ---
ssl._create_default_https_context = ssl._create_unverified_context

# Initialize model as None. It will be loaded by the Celery worker.
model = None

@worker_process_init.connect
def on_worker_init(**_):
    """
    Load the Whisper model only once when a Celery worker process starts.
    """
    global model
    logger.info("Celery worker process initializing...")
    model = whisper.load_model("base")
    logger.info("Whisper model loaded into worker process.")


@shared_task
def process_video_task(video_id):
    """
    A Celery task to process a video:
    1. Burns the original (Malay) subtitles directly into the video.
    2. Provides other selected languages as downloadable .srt files.
    3. Saves the final video to a title-based directory structure.
    """
    if model is None:
        logger.error("Whisper model is not loaded in the Celery worker!")
        raise RuntimeError("Whisper model not loaded. Aborting task.")

    logger.info(f"Starting video processing for video_id: {video_id}")
    video = None
    try:
        video = Video.objects.get(id=video_id)
        video.status = 'processing'
        video.save()
        logger.info(f"Video status set to 'processing' for video_id: {video_id}")

        # 1. Transcribe Audio (assuming Malay as per requirement)
        logger.info(f"Step 1: Starting audio transcription for video_id: {video_id}")
        result = model.transcribe(video.original_video.path, fp16=True)
        detected_language = result['language']
        logger.info(f"Transcription complete. Detected language: '{detected_language}' for video_id: {video_id}")
        
        # 2. Save Original (Malay) Transcription
        logger.info(f"Step 2: Saving original '{detected_language}' subtitle file for video_id: {video_id}")
        original_srt_path = os.path.join(settings.MEDIA_ROOT, 'subtitles', f'{video.id}_{detected_language}.srt')
        os.makedirs(os.path.dirname(original_srt_path), exist_ok=True)
        with open(original_srt_path, "w", encoding="utf-8") as srt_file:
            for i, segment in enumerate(result['segments']):
                start_time = str(datetime.timedelta(seconds=int(segment['start']))) + ',000'
                end_time = str(datetime.timedelta(seconds=int(segment['end']))) + ',000'
                text = segment['text']
                srt_file.write(f"{i+1}\n{start_time} --> {end_time}\n{text.strip()}\n\n")
        
        with open(original_srt_path, 'rb') as f:
            video.subtitles.create(language=detected_language, srt_file=ContentFile(f.read(), name=f'{video.id}_{detected_language}.srt'))
        logger.info(f"Original '{detected_language}' subtitle saved for video_id: {video_id}")

        # 3. Generate .srt files for other requested languages
        logger.info(f"Step 3: Generating separate .srt files for other languages for video_id: {video_id}")
        
        for lang in video.languages:
            if lang == detected_language:
                continue

            logger.info(f"Translating from '{detected_language}' to '{lang}' for video_id: {video_id}")
            translated_srt_path = os.path.join(settings.MEDIA_ROOT, 'subtitles', f'{video.id}_{lang}.srt')
            has_content = False
            with open(translated_srt_path, "w", encoding="utf-8") as srt_file:
                for i, segment in enumerate(result['segments']):
                    logger.info(f"Translating segment {i+1}/{len(result['segments'])} to '{lang}' for video_id: {video_id}")
                    start_time = str(datetime.timedelta(seconds=int(segment['start']))) + ',000'
                    end_time = str(datetime.timedelta(seconds=int(segment['end']))) + ',000'
                    translated_text = GoogleTranslator(source=detected_language, target=lang).translate(segment['text'])
                    if translated_text and translated_text.strip():
                        srt_file.write(f"{i+1}\n{start_time} --> {end_time}\n{translated_text.strip()}\n\n")
                        has_content = True
            
            if has_content:
                with open(translated_srt_path, 'rb') as f:
                    video.subtitles.create(language=lang, srt_file=ContentFile(f.read(), name=f'{video.id}_{lang}.srt'))
                logger.info(f"Translation to '{lang}' successful for video_id: {video_id}")
            else:
                os.remove(translated_srt_path)
                logger.warning(f"Translation to '{lang}' produced empty file, skipping. video_id: {video_id}")

        # 4. Burn original subtitles into the video
        logger.info(f"Step 4: Starting ffmpeg processing to burn in '{detected_language}' subtitles for video_id: {video_id}")
        
        # Define the output path based on the new model structure
        output_filename = f"{video.id}.mp4"
        output_folder = os.path.join(settings.MEDIA_ROOT, 'processed_videos', slugify(video.title))
        processed_video_path = os.path.join(output_folder, output_filename)
        os.makedirs(output_folder, exist_ok=True)
        
        input_video = ffmpeg.input(video.original_video.path)
        input_audio = input_video.audio

        (
            ffmpeg
            .input(video.original_video.path)
            .filter('subtitles', original_srt_path)
            .output(input_audio, processed_video_path) # Combine filtered video with original audio
            .run(overwrite_output=True, quiet=False)
        )
        logger.info(f"ffmpeg burn-in processing complete for video_id: {video_id}")

        # 5. Save processed video to model
        logger.info(f"Step 5: Saving processed video to model for video_id: {video_id}")
        with open(processed_video_path, 'rb') as f:
            video.processed_video.save(output_filename, ContentFile(f.read()))

        video.status = 'complete'
        video.processed_at = datetime.datetime.now()
        video.save()
        logger.info(f"Video processing complete for video_id: {video_id}. Status set to 'complete'.")

    except Exception as e:
        logger.error(f"An error occurred during video processing for video_id: {video_id}: {e}", exc_info=True)
        if video:
            video.status = 'failed'
            video.save()
            logger.warning(f"Video status set to 'failed' for video_id: {video_id}")
    finally:
        ssl._create_default_https_context = ssl.create_default_context
