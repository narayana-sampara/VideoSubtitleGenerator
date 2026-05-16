import type { VideoRecord } from "@/lib/api";

export function VideoPlayer({ video }: { video: VideoRecord }) {
  const src = video.processed_video_url || video.original_video_url;

  if (!src) {
    return <div className="aspect-video rounded-2xl border border-white/10 bg-black/35" />;
  }

  return (
    <video
      className="aspect-video w-full rounded-2xl bg-black"
      src={src}
      controls
      preload="metadata"
    />
  );
}
