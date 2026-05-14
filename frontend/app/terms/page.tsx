import type { Metadata } from "next";
import { FooterPageContent } from "../footer-page-content";

export const metadata: Metadata = {
  title: "Terms of Service"
};

export default function TermsPage() {
  return (
    <FooterPageContent
      eyebrow="Legal"
      title="Terms of Service"
      description="These terms outline expected use of MeridianScribe for uploading videos and generating subtitled output."
      details={[
        {
          title: "User responsibility",
          body: "You are responsible for the content you upload and must have the rights required to process and distribute the resulting videos."
        },
        {
          title: "Service availability",
          body: "Processing depends on infrastructure, file quality, and queue load. The service may be unavailable during maintenance or unexpected outages."
        },
        {
          title: "Output accuracy",
          body: "AI-generated subtitles can contain errors. Review completed videos before publishing or relying on subtitles for critical use cases."
        },
        {
          title: "Acceptable use",
          body: "Do not upload unlawful content, attempt to disrupt the service, or use the application in ways that violate applicable regulations."
        }
      ]}
      ctaLabel="Contact support"
      ctaHref="mailto:contact@meridianscribe.com"
    />
  );
}
