/** Theme and palette: applied as classes on <html> and remembered in localStorage. */
export const PALETTES = [
  { id: "amber", label: "amber" },
  { id: "nord", label: "nord" },
  { id: "gruvbox", label: "gruvbox" },
  { id: "rosepine", label: "rosé pine" },
] as const;
export type PaletteId = (typeof PALETTES)[number]["id"];
export type Theme = "dark" | "light";

function read(key: string): string | null {
  try {
    return localStorage.getItem(key);
  } catch {
    return null;
  }
}

function write(key: string, value: string): void {
  try {
    localStorage.setItem(key, value);
  } catch {
    // Storage can be unavailable (private mode); the choice then lasts for the visit.
  }
}

export function storedTheme(): Theme {
  const saved = read("theme");
  if (saved === "dark" || saved === "light") return saved;
  return window.matchMedia?.("(prefers-color-scheme: light)").matches ? "light" : "dark";
}

export function storedPalette(): PaletteId {
  const saved = read("palette");
  return PALETTES.some((p) => p.id === saved) ? (saved as PaletteId) : "amber";
}

export function applyTheme(theme: Theme, remember = false): void {
  document.documentElement.classList.toggle("light", theme === "light");
  if (remember) write("theme", theme);
}

export function applyPalette(palette: PaletteId, remember = false): void {
  const root = document.documentElement;
  PALETTES.forEach((p) => root.classList.remove(`palette-${p.id}`));
  if (palette !== "amber") root.classList.add(`palette-${palette}`);
  if (remember) write("palette", palette);
}
