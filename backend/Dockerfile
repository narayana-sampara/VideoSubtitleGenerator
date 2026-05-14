# Dockerfile (web/worker) - CPU-only
FROM python:3.10-slim-bookworm

# Keep python output unbuffered (so logs show immediately)
ENV PYTHONUNBUFFERED=1
ENV HF_HOME=/code/huggingface_cache
ENV TRANSFORMERS_CACHE=/code/huggingface_cache

WORKDIR /code

# system deps needed for building and running typical Python ML libs
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
      build-essential cmake git wget libgomp1 libsndfile1 netcat-openbsd \
      pkg-config libcairo2-dev ffmpeg \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

# copy requirements first so docker layer caching helps during development
COPY requirements.txt /code/requirements.txt

# Upgrade pip
RUN pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org --upgrade pip setuptools wheel

# Install Python dependencies
RUN pip install \
    --no-cache-dir \
    --trusted-host pypi.org \
    --trusted-host files.pythonhosted.org \
    -r /code/requirements.txt

# Copy application
COPY ./subtitle_generator /code
COPY ./training /code/training

# Ensure entrypoint is executable
RUN chmod +x /code/entrypoint.sh

EXPOSE 8000

# Use your entrypoint (runs migrations and starts server)
CMD ["sh", "/code/entrypoint.sh"]
