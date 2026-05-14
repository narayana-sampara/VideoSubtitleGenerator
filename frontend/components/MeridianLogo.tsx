import Link from "next/link";

export function MeridianMark({ className = "h-10 w-10" }: { className?: string }) {
  return (
    <svg className={className} viewBox="0 0 64 64" role="img" aria-label="MeridianScribe">
      <defs>
        <linearGradient id="meridian-mark" x1="7" x2="58" y1="8" y2="57" gradientUnits="userSpaceOnUse">
          <stop stopColor="#fff1d6" />
          <stop offset="0.46" stopColor="#ff9d66" />
          <stop offset="1" stopColor="#74e6c8" />
        </linearGradient>
      </defs>
      <rect width="64" height="64" rx="18" fill="#10131b" />
      <path d="M16 39.5c9.8 1.8 17.5-4.8 22.2-16.5 1.4-3.4 6.3-3 7.1.6l2.7 12.1c.5 2.1 2.3 3.5 4.4 3.5" fill="none" stroke="url(#meridian-mark)" strokeLinecap="round" strokeWidth="5.8" />
      <path d="M17 24h13M17 32h9M17 40h16" stroke="#fff7ec" strokeLinecap="round" strokeWidth="3.3" />
      <circle cx="48" cy="20" r="4" fill="#ffcf7a" />
    </svg>
  );
}

export function MeridianLogo() {
  return (
    <Link href="/" className="focus-ring flex min-w-0 items-center gap-3 rounded-2xl text-cream">
      <MeridianMark />
      <span className="truncate text-base font-semibold tracking-[0.01em]">MeridianScribe</span>
    </Link>
  );
}
