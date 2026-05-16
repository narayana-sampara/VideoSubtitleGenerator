"use client";

import { useState } from "react";
import { uploadVideo, type UploadResponse } from "@/lib/api";

export function useVideoUpload() {
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function upload(input: { title: string; language: string; file: File }) {
    setIsUploading(true);
    setError(null);
    try {
      const result: UploadResponse = await uploadVideo(input);
      localStorage.setItem(`video-token:${result.video.id}`, result.token);
      return result;
    } catch (err) {
      const message = err instanceof Error ? err.message : "Upload failed";
      setError(message);
      throw err;
    } finally {
      setIsUploading(false);
    }
  }

  return { upload, isUploading, error };
}
