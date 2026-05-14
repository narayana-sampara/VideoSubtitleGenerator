"use client";

import { FolderOpen, Home, LogIn, LogOut, Menu, Sparkles, Upload, UserRound, X } from "lucide-react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { clearAuthSession, getStoredUser, isGuestSession, logout as logoutUser, type AuthUser } from "@/lib/api";
import { cn } from "@/lib/utils";
import { MeridianLogo } from "@/components/MeridianLogo";
import { Button } from "@/components/ui/button";

const primaryLinks = [
  { href: "/", label: "Home", icon: Home },
  { href: "/upload", label: "Upload", icon: Upload },
  { href: "/library", label: "Library", icon: FolderOpen },
  { href: "/features", label: "Features", icon: Sparkles }
];

export function AuthNav() {
  const router = useRouter();
  const pathname = usePathname();
  const [user, setUser] = useState<AuthUser | null>(null);
  const [isGuest, setIsGuest] = useState(true);
  const [open, setOpen] = useState(false);

  useEffect(() => {
    function syncUser() {
      setUser(getStoredUser());
      setIsGuest(isGuestSession());
    }

    syncUser();
    window.addEventListener("auth-session-changed", syncUser);
    return () => window.removeEventListener("auth-session-changed", syncUser);
  }, []);

  async function logout() {
    try {
      await logoutUser();
    } catch {
      // Local state should still clear when the server token has already expired.
    }
    clearAuthSession();
    setUser(null);
    setIsGuest(true);
    setOpen(false);
    router.refresh();
  }

  const links = (
    <>
      {primaryLinks.slice(1).map((item) => (
        <Link
          key={item.href}
          className={cn(
            "focus-ring rounded-2xl px-3 py-2 text-sm text-cream/68 transition hover:bg-white/8 hover:text-cream",
            pathname === item.href && "bg-white/10 text-cream"
          )}
          href={item.href}
          onClick={() => setOpen(false)}
        >
          {item.label}
        </Link>
      ))}
    </>
  );

  return (
    <>
      <nav className="mx-auto max-w-7xl px-4 py-3 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between gap-3">
          <MeridianLogo />
          <button
            className="focus-ring rounded-2xl border border-white/10 p-2 text-cream md:hidden"
            type="button"
            aria-label={open ? "Close navigation" : "Open navigation"}
            aria-expanded={open}
            onClick={() => setOpen((value) => !value)}
          >
            {open ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </button>
          <div className="hidden items-center gap-1 md:flex">{links}</div>
          <div className="hidden items-center gap-2 md:flex">
            {user ? (
              <>
                <span className="inline-flex items-center gap-2 rounded-2xl border border-white/10 bg-white/8 px-3 py-2 text-sm text-cream/78">
                  <UserRound className="h-4 w-4 text-sunrise" />
                  {user.username}
                </span>
                <Button variant="ghost" size="sm" onClick={() => void logout()} type="button">
                  <LogOut className="h-4 w-4" />
                  Logout
                </Button>
              </>
            ) : (
              <>
                {isGuest && <span className="rounded-2xl bg-white/8 px-3 py-2 text-xs text-cream/55">Guest studio</span>}
                <Button asChild variant="ghost" size="sm">
                  <Link href="/login">
                    <LogIn className="h-4 w-4" />
                    Login
                  </Link>
                </Button>
                <Button asChild size="sm">
                  <Link href="/signup">Start free</Link>
                </Button>
              </>
            )}
          </div>
        </div>
        {open ? (
          <div className="mt-3 grid gap-2 border-t border-white/10 pt-3 text-sm md:hidden">
            {links}
            {user ? (
              <>
                <span className="px-3 py-2 text-cream/60">{user.username}</span>
                <button className="focus-ring rounded-2xl px-3 py-2 text-left text-cream/70 hover:bg-white/8" onClick={() => void logout()} type="button">
                  Logout
                </button>
              </>
            ) : (
              <>
                <Link className="focus-ring rounded-2xl px-3 py-2 text-cream/70 hover:bg-white/8" href="/login" onClick={() => setOpen(false)}>
                  Login
                </Link>
                <Link className="focus-ring rounded-2xl bg-sunrise px-3 py-2 font-semibold text-ink" href="/signup" onClick={() => setOpen(false)}>
                  Start free
                </Link>
              </>
            )}
          </div>
        ) : null}
      </nav>
      <nav className="fixed inset-x-3 bottom-3 z-50 grid grid-cols-4 rounded-[1.4rem] border border-white/10 bg-ink/82 p-1.5 shadow-glass backdrop-blur-2xl md:hidden" aria-label="Mobile primary navigation">
        {primaryLinks.map((item) => {
          const Icon = item.icon;
          const active = pathname === item.href;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "focus-ring flex flex-col items-center gap-1 rounded-2xl px-2 py-2 text-[11px] text-cream/58",
                active && "bg-white/10 text-sunrise"
              )}
            >
              <Icon className="h-4 w-4" />
              {item.label}
            </Link>
          );
        })}
      </nav>
    </>
  );
}
