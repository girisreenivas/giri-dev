import { useCallback, useEffect, useState } from "react";
import { PALETTES, applyPalette, applyTheme, storedPalette, storedTheme, type PaletteId, type Theme } from "../lib/preferences";

function typingInField(event: KeyboardEvent): boolean {
  const target = event.target as HTMLElement | null;
  return !!target && (/INPUT|TEXTAREA|SELECT/.test(target.tagName) || target.isContentEditable);
}

/** Theme and palette state, with the t and p shortcuts. */
export function usePreferences() {
  const [theme, setTheme] = useState<Theme>(storedTheme);
  const [palette, setPalette] = useState<PaletteId>(storedPalette);

  const toggleTheme = useCallback(() => {
    setTheme((current) => {
      const next = current === "dark" ? "light" : "dark";
      applyTheme(next, true);
      return next;
    });
  }, []);

  const cyclePalette = useCallback(() => {
    setPalette((current) => {
      const i = PALETTES.findIndex((p) => p.id === current);
      const next = PALETTES[(i + 1) % PALETTES.length]!.id;
      applyPalette(next, true);
      return next;
    });
  }, []);

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (event.metaKey || event.ctrlKey || event.altKey || typingInField(event)) return;
      if (event.key === "t") toggleTheme();
      if (event.key === "p") cyclePalette();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [toggleTheme, cyclePalette]);

  return { theme, palette, toggleTheme, cyclePalette };
}

/** j and k move focus through elements marked data-nav-item. */
export function useListKeys() {
  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if ((event.key !== "j" && event.key !== "k") || event.metaKey || event.ctrlKey || event.altKey || typingInField(event)) return;
      const items = [...document.querySelectorAll<HTMLElement>("[data-nav-item]")];
      if (!items.length) return;
      const i = items.indexOf(document.activeElement as HTMLElement);
      const next = event.key === "j" ? Math.min(items.length - 1, i + 1) : Math.max(0, i - 1);
      items[next]?.focus();
      event.preventDefault();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);
}
