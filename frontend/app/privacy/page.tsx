import type { Metadata } from "next";
import { FooterPageContent } from "../footer-page-content";

export const metadata: Metadata = {
  title: "Privacy Policy"
};

export default function PrivacyPage() {
  return (
    <FooterPageContent
      eyebrow="Legal"
      title="Privacy Policy"
      description="This page summarizes how MeridianScribe treats account, upload, and processing information inside the application."
      details={[
        {
          title: "Information you provide",
          body: "The service may store account details, uploaded video metadata, selected language, processing status, and generated output links needed to operate the product."
        },
        {
          title: "Video processing",
          body: "Uploaded media is used to extract audio, generate subtitles, align captions, and render the final burned-in video."
        },
        {
          title: "Access controls",
          body: "Authenticated sessions and video tokens are used to associate library items and sensitive actions with the correct user or upload session."
        },
        {
          title: "Support contact",
          body: "For privacy questions or deletion requests, contact the team at contact@meridianscribe.com."
        }
      ]}
      ctaLabel="Contact support"
      ctaHref="mailto:contact@meridianscribe.com"
    />
  );
}
