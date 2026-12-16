import { useEffect, type ReactNode } from "react";
import { useLocation } from "react-router";
import { StatusBar } from "./StatusBar";
import { useListKeys } from "./usePreferences";

/** Page frame: skip link, content, and the status bar. Scrolls to #hash targets. */
export function Layout({ title, children }: { title?: string; children: ReactNode }) {
  useListKeys();
  const { hash } = useLocation();
  useEffect(() => {
    document.title = title ? `${title} · giri.dev` : "giri.dev · things I build with AI";
  }, [title]);
  useEffect(() => {
    if (hash) document.getElementById(hash.slice(1))?.scrollIntoView();
  }, [hash]);
  return (
    <div className="flex min-h-screen flex-col bg-background text-sm text-foreground">
      <a href="#main" className="sr-only focus:not-sr-only focus:absolute focus:left-2 focus:top-2 focus:bg-card focus:px-2 focus:py-1">
        Skip to content
      </a>
      <main id="main" className="mx-auto grid w-full max-w-6xl flex-1 content-start grid-cols-1 gap-5 p-4 pt-8 lg:grid-cols-3">
        {children}
      </main>
      <StatusBar />
    </div>
  );
}
