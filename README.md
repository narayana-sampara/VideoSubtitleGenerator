Video Subtitle Generator

This repository contains a Django-based subtitle application with a background worker for video processing and a separate training flow for adapting the transcription model used by the worker.

Current monorepo layout:

- `backend/subtitle_generator/` contains the Django app, REST API, WebSocket consumers, and Celery worker.
- `frontend/` contains the Next.js App Router client.
- `backend/training/` contains training scripts and training documentation.
- `docker-compose.yml` starts frontend, backend, worker, PostgreSQL, and Redis services.

API documentation lives in `docs/api.md`; architecture decisions live in `docs/architecture-decisions.md`.

The repository has two main paths.

1. Runtime path
   Upload video, extract audio, transcribe, align, segment subtitles, write SRT, and optionally burn subtitles into video.

2. Training path
   Extract audio, segment using subtitle timestamps, build train and validation manifests, fine-tune a Whisper-compatible model, evaluate it, convert it for worker use, and point the worker to the converted model.

Project structure

`backend/subtitle_generator/`
Main Django project and worker code.

`backend/subtitle_generator/video_processor/tasks.py`
Main worker subtitle pipeline.

`backend/training/`
Training scripts, manifests, evaluation reports, and checkpoints.

`backend/requirements.txt`
Runtime dependencies.

`backend/requirements.training.txt`
Training dependencies.

`docker-compose.yml`
Frontend, backend, worker, PostgreSQL, and Redis services.

Runtime flow

1. User uploads a video.
2. Celery worker receives the task.
3. FFmpeg extracts normalized audio from the video.
4. WhisperX runs transcription.
5. WhisperX performs alignment.
6. Subtitle segmentation logic builds subtitle cues.
7. SRT is written.
8. FFmpeg can burn subtitles back into the video.

Main runtime code path

The active runtime path is:

`backend/subtitle_generator/video_processor/tasks.py`

This is the file to update when changing worker subtitle behavior, subtitle segmentation, or worker model loading.

Runtime setup

Open the project:

```bash
git clone <your-repo-url>
cd VideoSubtitleGenerator
```

Build and run:

```bash
docker compose build --no-cache
docker compose up -d
docker compose exec backend python manage.py migrate
```

Default upload page:

```text
http://<SERVER_IP>:8002/upload/
```

SQLite to PostgreSQL data migration

If you already have local data in `backend/subtitle_generator/db.sqlite3`, export it before using the new PostgreSQL database, then load it into a fresh PostgreSQL volume:

```bash
docker compose run --rm --no-deps -e DATABASE_ENGINE=sqlite backend sh -c "python manage.py dumpdata --natural-foreign --natural-primary --exclude contenttypes --exclude auth.Permission --indent 2 > /code/sqlite-data.json"
docker compose run --rm backend python manage.py migrate
docker compose run --rm backend python manage.py loaddata /code/sqlite-data.json
```

Training flow

The training flow produces a Whisper-compatible checkpoint that is later converted and used by the main worker.

Step 1
Prepare the input assets:

```text
training/data/raw/
training/data/reference_srt/
training/data/baseline_srt/
```

Expected files:

```text
training/data/raw/source_video.mp4
training/data/reference_srt/reference.srt
training/data/baseline_srt/output.srt
```

Step 2
Extract normalized audio from the video:

```bash
python training/scripts/extract_audio.py \
  --video "training/data/raw/source_video.mp4" \
  --output "training/data/extracted_audio/source_video.wav"
```

Step 3
Build segmented training data from subtitle timestamps:

```bash
python training/scripts/build_dataset_from_srt.py \
  --audio "training/data/extracted_audio/source_video.wav" \
  --srt "training/data/reference_srt/reference.srt" \
  --segments-dir "training/data/segments/source_video" \
  --manifest "training/data/manifests/source_video.jsonl"
```

This creates:

1. Segment audio files in `training/data/segments/source_video/`
2. A manifest file containing audio path, text, and timestamps

Step 4
Evaluate current subtitle output against the reference:

```bash
python training/scripts/evaluate_srt_against_reference.py \
  --reference "training/data/reference_srt/reference.srt" \
  --candidate "training/data/baseline_srt/output.srt" \
  --report "training/outputs/eval_reports/baseline_report.json"
```

Step 5
Create train and validation splits:

```bash
python training/scripts/train_poc_asr.py \
  --manifest "training/data/manifests/source_video.jsonl" \
  --output-dir "training/outputs/checkpoints/training_run_01"
```

This creates:

1. `train.jsonl`
2. `validation.jsonl`
3. Dataset readiness output

Step 6
Train the Whisper-compatible model:

```bash
python training/scripts/train_whisper_poc.py \
  --train-manifest "training/outputs/checkpoints/training_run_01/train.jsonl" \
  --validation-manifest "training/outputs/checkpoints/training_run_01/validation.jsonl" \
  --output-dir "training/outputs/checkpoints/whisper_training_run_01" \
  --model-name "openai/whisper-medium" \
  --epochs 3
```

Step 7
Run inference on sample validation records:

```bash
python training/scripts/infer_whisper_poc.py \
  --manifest "training/outputs/checkpoints/training_run_01/validation.jsonl" \
  --model-path "training/outputs/checkpoints/whisper_training_run_01" \
  --num-samples 10 \
  --report "training/outputs/eval_reports/whisper_training_samples.json"
```

Training environment setup

Create the training virtual environment:

```bash
cd /home/ubuntu/VideoSubtitleGenerator
python3 -m venv .venv-training
source .venv-training/bin/activate
python -m pip install --upgrade pip
```

Install training dependencies:

```bash
pip install -r requirements.training.txt
```

Install GPU-enabled PyTorch:

```bash
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu121
```

Verify GPU visibility:

```bash
nvidia-smi
python -c "import torch; print(torch.cuda.is_available()); print(torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'no-gpu')"
```

Model download behavior

Runtime model loading

The worker uses the configured runtime model path or model name from the runtime configuration and environment variables.

Training model loading

The training script downloads the requested Hugging Face Whisper model automatically when you run:

```bash
python training/scripts/train_whisper_poc.py ...
```

Example:

```bash
--model-name "openai/whisper-medium"
```

This downloads:

1. model weights
2. tokenizer files
3. processor files

into the Hugging Face cache for the active environment.

Optional Hugging Face token:

```bash
export HF_TOKEN=<your_token>
```

This is optional for public models, but useful for download limits and faster access.

Common model choices:

```text
openai/whisper-small
openai/whisper-medium
openai/whisper-large-v3
```

Recommended first training model:

```text
openai/whisper-medium
```

How to know training completed

Training is complete when both conditions are true:

1. The Python command returns to the shell prompt.
2. `final_metrics.json` exists in the output directory.

Check with:

```bash
ls /home/ubuntu/VideoSubtitleGenerator/training/outputs/checkpoints/whisper_training_run_01/final_metrics.json
cat /home/ubuntu/VideoSubtitleGenerator/training/outputs/checkpoints/whisper_training_run_01/final_metrics.json
```

What training metrics mean

WER and CER produced during training come from the validation split used by the training script.

That means:

1. the model predicts text for validation audio segments
2. those predictions are compared against validation reference text

These metrics are training and validation metrics. They are not yet the final worker-generated SRT comparison.

Worker integration for production

The main worker uses WhisperX with a faster-whisper and CTranslate2 style inference path. A Hugging Face fine-tuned Whisper checkpoint is not directly usable by the worker without conversion.

Production integration flow:

1. Train the Whisper-compatible model with `train_whisper_poc.py`.
2. Select the checkpoint to promote.
3. Convert that checkpoint into a worker-compatible model directory.
4. Place the converted model in a path visible to the worker container.
5. Point the worker to the converted model path.
6. Restart the worker.
7. Generate a fresh subtitle output through the normal worker flow.

Expected conversion command:

```bash
ct2-transformers-converter \
  --model /home/ubuntu/VideoSubtitleGenerator/training/outputs/checkpoints/whisper_training_run_01 \
  --output_dir /home/ubuntu/VideoSubtitleGenerator/training/outputs/worker_models/whisper_training_ct2 \
  --copy_files tokenizer.json preprocessor_config.json
```

If you want to convert a specific checkpoint directory instead of the final output directory, replace the `--model` path accordingly.

How to point the worker to the trained model

The converted model directory must be visible inside the worker container.

Set the worker model path in the worker environment:

```text
WHISPER_MODEL_PATH=/code/training/outputs/worker_models/whisper_training_ct2
```

Then restart the worker:

```bash
docker compose restart worker
```

After restart, use the normal upload flow again. The rest of the worker path remains unchanged:

1. audio extraction
2. transcription
3. alignment
4. segmentation
5. SRT generation
6. optional burn-in

Recommended production integration sequence

1. Train and validate the Whisper-compatible checkpoint.
2. Run sample inference on validation segments.
3. Convert the selected checkpoint to CTranslate2 format.
4. Update `WHISPER_MODEL_PATH` in the worker configuration.
5. Restart worker.
6. Generate new subtitle output through the normal worker flow.
7. Compare worker-generated SRT against the target reference.

Operational notes

Training files, checkpoints, local environments, audio, video, and generated subtitle artifacts should stay out of git.

The runtime worker logic belongs in:

`subtitle_generator/video_processor/tasks.py`

The training scripts remain separate from runtime worker logic and are used to prepare, train, evaluate, and export models.
