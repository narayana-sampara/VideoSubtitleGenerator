import type { Metadata } from "next";
import { FooterPageContent } from "../footer-page-content";

export const metadata: Metadata = {
  title: "Cookie Policy"
};

export default function CookiesPage() {
  return (
    <FooterPageContent
      eyebrow="Legal"
      title="Cookie Policy"
      description="MeridianScribe uses local browser storage and session data to keep the application workflow usable across uploads and page visits."
      details={[
        {
          title: "Session storage",
          body: "Authentication tokens and guest session details may be stored in the browser so navigation and protected actions continue to work."
        },
        {
          title: "Video tokens",
          body: "The app stores per-video access tokens locally when needed so status pages, library actions, and downloads can resolve correctly."
        },
        {
          title: "Essential behavior",
          body: "These storage mechanisms support core application behavior such as login state, upload status, and video library access."
        },
        {
          title: "Managing storage",
          body: "You can clear browser site data from your browser settings, though doing so may sign you out or remove local references to upload sessions."
        }
      ]}
      ctaLabel="Contact support"
      ctaHref="mailto:contact@meridianscribe.com"
    />
  );
}
