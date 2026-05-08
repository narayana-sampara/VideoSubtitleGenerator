#!/usr/bin/env bash
# setup_training.sh — bootstrap the training virtual-environment on Linux / WSL2
# Run from the repository root:
#   chmod +x setup_training.sh && ./setup_training.sh

set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

step() { printf '\n\033[1;36m==> %s\033[0m\n' "$1"; }
fail() { printf '\033[1;31mERROR: %s\033[0m\n' "$1" >&2; exit 1; }

# ── 1. Prerequisites ────────────────────────────────────────────
step "Checking prerequisites"

command -v python3 >/dev/null 2>&1 || fail "python3 not found. Install Python 3.10+."
command -v ffmpeg  >/dev/null 2>&1 || fail "ffmpeg not found. Install with: sudo apt install ffmpeg"

PYTHON_VER=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
echo "  python3 : $PYTHON_VER"
echo "  ffmpeg  : $(ffmpeg -version 2>&1 | head -1)"

# ── 2. Virtual environment ──────────────────────────────────────
VENV_DIR=".venv-training"

step "Creating virtual environment at $VENV_DIR"
if [ ! -d "$VENV_DIR" ]; then
    python3 -m venv "$VENV_DIR"
fi
# shellcheck disable=SC1091
source "$VENV_DIR/bin/activate"
python -m pip install --upgrade pip --quiet

# ── 3. Install training dependencies ────────────────────────────
step "Installing requirements.training.txt"
pip install -r requirements.training.txt --quiet

# ── 4. Install PyTorch ───────────────────────────────────────────
step "Installing PyTorch (checking for CUDA)"

if python -c "import torch; assert torch.cuda.is_available()" 2>/dev/null; then
    echo "  CUDA-enabled PyTorch already installed."
else
    # Try GPU first; fall back to CPU
    if command -v nvidia-smi >/dev/null 2>&1; then
        echo "  NVIDIA GPU detected — installing CUDA 12.1 wheels."
        pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu121 --quiet
    else
        echo "  No NVIDIA GPU detected — installing CPU-only wheels."
        pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu --quiet
    fi
fi

# ── 5. Verify GPU visibility ────────────────────────────────────
step "Verifying PyTorch"
python -c "
import torch, torchaudio
cuda = torch.cuda.is_available()
device = torch.cuda.get_device_name(0) if cuda else 'cpu-only'
print(f'  torch        : {torch.__version__}')
print(f'  torchaudio   : {torchaudio.__version__}')
print(f'  CUDA visible : {cuda}')
print(f'  device       : {device}')
"

# ── 6. Create training data directories ──────────────────────────
step "Ensuring training data directories exist"
mkdir -p training/data/raw
mkdir -p training/data/reference_srt
mkdir -p training/data/baseline_srt
mkdir -p training/data/extracted_audio
mkdir -p training/data/segments
mkdir -p training/data/manifests
mkdir -p training/outputs/eval_reports
mkdir -p training/outputs/checkpoints
mkdir -p training/outputs/worker_models
echo "  Directories ready."

# ── Done ─────────────────────────────────────────────────────────
step "Training environment ready"
cat <<EOF

  Activate with : source $VENV_DIR/bin/activate
  Deactivate    : deactivate

  Next steps (run from repo root, inside the venv):

  1. Place source video in training/data/raw/
  2. Place reference SRT in training/data/reference_srt/
  3. Place baseline SRT in training/data/baseline_srt/
  4. Extract audio:
       python training/scripts/extract_audio.py \\
         --video training/data/raw/source_video.mp4 \\
         --output training/data/extracted_audio/source_video.wav
  5. Build dataset:
       python training/scripts/build_dataset_from_srt.py \\
         --audio training/data/extracted_audio/source_video.wav \\
         --srt training/data/reference_srt/reference.srt \\
         --segments-dir training/data/segments/source_video \\
         --manifest training/data/manifests/source_video.jsonl
  6. Evaluate baseline:
       python training/scripts/evaluate_srt_against_reference.py \\
         --reference training/data/reference_srt/reference.srt \\
         --candidate training/data/baseline_srt/output.srt \\
         --report training/outputs/eval_reports/baseline_report.json
  7. Prepare train/val splits:
       python training/scripts/train_poc_asr.py \\
         --manifest training/data/manifests/source_video.jsonl \\
         --output-dir training/outputs/checkpoints/training_run_01
  8. Train:
       python training/scripts/train_whisper_poc.py \\
         --train-manifest training/outputs/checkpoints/training_run_01/train.jsonl \\
         --validation-manifest training/outputs/checkpoints/training_run_01/validation.jsonl \\
         --output-dir training/outputs/checkpoints/whisper_training_run_01 \\
         --model-name openai/whisper-medium \\
         --epochs 3

EOF
