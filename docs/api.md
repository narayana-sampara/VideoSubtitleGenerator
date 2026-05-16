# API

Base URL: `http://localhost:8002/api/v1`

OpenAPI schema: `/api/schema/`

Swagger UI: `/api/docs/`

## Supported Languages

`GET /languages/`

Returns active subtitle/transcription language options. The initial seeded language set includes English, Hindi, Tamil, Telugu, Spanish, Malay, Thai, and Vietnamese. Upload clients may also send `auto` to let the worker detect the language.

## Upload Video

`POST /videos/upload/`

Multipart fields:

- `title`: display title.
- `language`: selected language code, or `auto`.
- `video_file`: uploaded video file.

Response includes the created video, a stateless JWT scoped to `video_id`, the status URL, and the WebSocket path.

## Get Status

`GET /videos/{id}/status/`

Requires `Authorization: Bearer <token>` where the token contains a matching `video_id` claim.

## Library

`GET /videos/`

Returns uploaded videos ordered by newest first.

## Delete Video

`DELETE /videos/{id}/`

Requires the matching video token.

## Progress WebSocket

`ws://localhost:8002/ws/videos/{id}/progress/?token=<token>`

The server sends JSON payloads containing `id`, `status`, `progress`, `error_message`, and download URLs when available.
