# Architecture Decisions

## 001 Monorepo Layout

The repository is organized into `backend/` and `frontend/` folders. The backend keeps the existing Django project structure under `backend/subtitle_generator/` to avoid rewriting imports and migrations.

## 002 API And Real-Time Boundary

Django REST Framework owns request/response APIs under `/api/v1/`. Channels owns progress streaming under `/ws/videos/{id}/progress/`. Celery persists progress to the `Video` row and emits the same update to the Channels group so polling and WebSocket clients see consistent state.

## 003 Video-Scoped Stateless Auth

Uploads return a JWT with a `video_id` claim. Status, delete, and WebSocket access validate that claim against the requested video id. This avoids introducing user accounts while still preventing arbitrary token reuse across videos.

## 004 Frontend Runtime

Next.js App Router with TypeScript and Tailwind is used for upload, status, and library views. The status hook uses WebSocket first and switches to polling when the socket closes.
