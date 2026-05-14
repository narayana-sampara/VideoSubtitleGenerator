"use client";

import { useEffect, useState } from "react";
import { fetchVideoStatus, getAccessToken, type VideoRecord } from "@/lib/api";
import { openVideoProgressSocket } from "@/lib/websocket";

export function useVideoStatus(id: string) {
  const [video, setVideo] = useState<VideoRecord | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const apiToken = getAccessToken() || localStorage.getItem(`video-token:${id}`);
    const videoToken = localStorage.getItem(`video-token:${id}`);
    if (!apiToken) {
      setError("Missing video access token.");
      return;
    }

    let pollingTimer: number | undefined;
    let socket: WebSocket | undefined;
    let active = true;

    const poll = async () => {
      try {
        const next = await fetchVideoStatus(id, apiToken);
        if (!active) {
          return;
        }
        setVideo(next);
        if (next.status === "complete" || next.status === "failed") {
          window.clearInterval(pollingTimer);
        }
      } catch (err) {
        setError(err instanceof Error ? err.message : "Unable to load video status.");
      }
    };

    if (videoToken) {
      socket = openVideoProgressSocket(
        id,
        videoToken,
        (next) => setVideo((current) => ({ ...(current ?? next), ...next })),
        () => {
          if (active) {
            pollingTimer = window.setInterval(poll, 5000);
          }
        }
      );
    } else {
      pollingTimer = window.setInterval(poll, 5000);
    }

    void poll();

    return () => {
      active = false;
      socket?.close();
      window.clearInterval(pollingTimer);
    };
  }, [id]);

  return { video, error };
}
