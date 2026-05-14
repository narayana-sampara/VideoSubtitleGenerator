import type { VideoRecord } from "./api";

export const WS_BASE_URL =
  process.env.NEXT_PUBLIC_WS_BASE_URL?.replace(/\/$/, "") || "ws://localhost:8002";

export function openVideoProgressSocket(
  id: string,
  token: string,
  onMessage: (video: VideoRecord) => void,
  onClose?: () => void
) {
  const socket = new WebSocket(
    `${WS_BASE_URL}/ws/videos/${id}/progress/?token=${encodeURIComponent(token)}`
  );

  socket.onmessage = (event) => {
    onMessage(JSON.parse(event.data) as VideoRecord);
  };
  socket.onclose = () => onClose?.();

  return socket;
}
