import type { Metadata, Viewport } from "next";
import { Playfair_Display, Space_Mono } from "next/font/google";
import Link from "next/link";
import { AuthNav } from "@/components/AuthNav";
import { MeridianMark } from "@/components/MeridianLogo";
import "./globals.css";

const spaceMono = Space_Mono({
  subsets: ["latin"],
  weight: ["400", "700"],
  variable: "--font-space-mono",
  display: "swap"
});

const playfair = Playfair_Display({
  subsets: ["latin"],
  weight: ["400", "700"],
  style: ["normal", "italic"],
  variable: "--font-playfair",
  display: "swap"
});

export const metadata: Metadata = {
  title: {
    default: "MeridianScribe",
    template: "%s | MeridianScribe"
  },
  description:
    "AI-powered subtitles, captions, and creator workflows for turning every video into global content.",
  metadataBase: new URL("https://meridianscribe.com"),
  icons: {
    icon: "/favicon.svg"
  },
  openGraph: {
    title: "MeridianScribe",
    description: "Cinematic AI subtitles and creator-first video localization workflows.",
    type: "website",
    siteName: "MeridianScribe"
  },
  twitter: {
    card: "summary_large_image",
    title: "MeridianScribe",
    description: "Turn every video into global content with AI subtitles that feel cinematic."
  }
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  themeColor: "#dde8f8"
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  const jsonLd = {
    "@context": "https://schema.org",
    "@type": "SoftwareApplication",
    name: "MeridianScribe",
    applicationCategory: "MultimediaApplication",
    operatingSystem: "Web",
    offers: { "@type": "Offer", price: "0", priceCurrency: "USD" }
  };

  return (
    <html lang="en" className={`${spaceMono.variable} ${playfair.variable}`}>
      <body className="min-h-screen bg-cinema-radial font-sans antialiased">
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }}
        />
        <div className="pointer-events-none fixed inset-x-0 top-0 z-0 h-72 bg-gradient-to-b from-white/55 to-transparent" />
        <div className="relative z-10 flex min-h-screen flex-col">
          <header className="sticky top-0 z-50 border-b border-line bg-mist/90 backdrop-blur-2xl">
            <AuthNav />
          </header>
          <main className="flex-1">{children}</main>
          <footer className="border-t border-line bg-panel/88 backdrop-blur-xl">
            <div className="mx-auto grid max-w-7xl gap-10 px-4 py-12 sm:px-6 lg:grid-cols-[1.3fr_2fr] lg:px-8">
              <div>
                <div className="flex items-center gap-3">
                  <MeridianMark />
                  <span className="text-lg font-semibold">MeridianScribe</span>
                </div>
                <p className="mt-4 max-w-md text-sm leading-6 text-ink-muted">
                  AI-native captioning for creators who need fast, cinematic, globally ready video.
                </p>
              </div>
              <div className="grid gap-8 sm:grid-cols-3">
                {[
                  { title: "Product", links: [["Features", "/features"], ["Pricing", "/pricing"], ["Languages", "/languages"]] },
                  { title: "Workspace", links: [["Upload", "/upload"], ["Library", "/library"], ["FAQ", "/faq"]] },
                  { title: "Company", links: [["About", "/about"], ["Privacy", "/privacy"], ["Terms", "/terms"], ["Cookies", "/cookies"]] }
                ].map((group) => (
                  <div key={group.title}>
                    <h2 className="text-sm font-semibold text-cream">{group.title}</h2>
                    <ul className="mt-4 space-y-3 text-sm text-cream/58">
                      {group.links.map(([label, href]) => (
                        <li key={href}>
                          <Link className="transition hover:text-sunrise" href={href}>
                            {label}
                          </Link>
                        </li>
                      ))}
                    </ul>
                  </div>
                ))}
              </div>
            </div>
            <div className="border-t border-line px-4 py-5 text-center text-xs text-ink-soft">
              Copyright {new Date().getFullYear()} MeridianScribe. All rights reserved.
            </div>
          </footer>
        </div>
      </body>
    </html>
  );
}

