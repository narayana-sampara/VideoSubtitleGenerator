import Link from "next/link";
import { ArrowRight } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";

type Detail = {
  title: string;
  body: string;
};

type FooterPageProps = {
  eyebrow: string;
  title: string;
  description: string;
  details: Detail[];
  ctaLabel?: string;
  ctaHref?: string;
};

export function FooterPageContent({
  eyebrow,
  title,
  description,
  details,
  ctaLabel = "Upload a video",
  ctaHref = "/upload"
}: FooterPageProps) {
  const isExternal = ctaHref.startsWith("mailto:") || ctaHref.startsWith("http");

  return (
    <section className="px-4 py-14 pb-28 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-7xl">
        <div className="max-w-3xl">
          <p className="text-sm font-semibold uppercase tracking-[0.2em] text-sunrise">{eyebrow}</p>
          <h1 className="cinematic-text mt-4 text-5xl font-semibold tracking-[-0.04em] text-cream">{title}</h1>
          <p className="mt-5 text-lg leading-8 text-cream/62">{description}</p>
        </div>

        <div className="mt-10 grid gap-5 md:grid-cols-2">
          {details.map((detail) => (
            <Card key={detail.title} className="p-6">
              <h2 className="text-lg font-semibold text-cream">{detail.title}</h2>
              <p className="mt-3 text-sm leading-6 text-cream/58">{detail.body}</p>
            </Card>
          ))}
        </div>

        <div className="mt-8 rounded-[1.6rem] border border-sunrise/20 bg-sunrise/10 p-6">
          <h2 className="text-2xl font-semibold tracking-[-0.02em] text-cream">Ready to create subtitles?</h2>
          <p className="mt-2 max-w-2xl text-sm leading-6 text-cream/62">
            Start with a real upload and track processing through transcription, alignment, and rendering.
          </p>
          <Button asChild className="mt-5">
            {isExternal ? (
              <a href={ctaHref}>
                {ctaLabel}
                <ArrowRight className="h-4 w-4" />
              </a>
            ) : (
              <Link href={ctaHref}>
                {ctaLabel}
                <ArrowRight className="h-4 w-4" />
              </Link>
            )}
          </Button>
        </div>
      </div>
    </section>
  );
}
