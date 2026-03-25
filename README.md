# Video Subtitle Generator

This project is a standalone Django application that generates subtitles for uploaded videos in multiple languages. It uses OpenAI's Whisper model for transcription and DeepL for translation, with Celery and Redis managing the asynchronous processing tasks. The entire application is containerized using Docker for easy setup and deployment.

## Features

-   **Video Upload**: Upload video files through a simple web interface.
-   **Multi-Language Subtitle Generation**: Select from a list of target languages for subtitle creation.
-   **Background Processing**: Video processing is handled asynchronously by Celery workers, so you can upload multiple videos without waiting.
-   **Status Tracking**: Monitor the real-time status of your video processing tasks.
-   **Containerized**: The entire stack (Django, Celery, Redis) is managed by Docker Compose for one-command setup.

## Prerequisites

-   [Docker](https://www.docker.com/get-started)
-   [Docker Compose](https://docs.docker.com/compose/install/)

## Getting Started

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/saikusal/VideoSubtitleGenerator.git
    cd VideoSubtitleGenerator
    ```

2.  **Build and run the application:**
    Use Docker Compose to build the images and start the services.
    ```bash
    docker-compose up --build
    ```
    The application will be accessible at [http://localhost:8001](http://localhost:8001).

## How to Use

1.  Navigate to [http://localhost:8001](http://localhost:8001) in your web browser.
2.  Fill in the video title.
3.  Select the video file you want to process.
4.  Choose one or more languages for subtitle generation.
5.  Click "Upload and Process".
6.  You will be redirected to a status page where you can monitor the progress of the subtitle generation.
7.  Once processing is complete, you can view the video and download the generated subtitle files.

## Project Structure

-   `subtitle_generator/`: The main Django project directory.
-   `video_processor/`: The Django app containing the core logic for video processing and subtitle generation.
-   `templates/`: Houses the Django templates for the user interface.
-   `Dockerfile`: Defines the Docker image for the Django application and Celery workers.
-   `docker-compose.yml`: Configures and links the `web`, `worker`, and `redis` services.
-   `requirements.txt`: Lists the Python dependencies for the project.
