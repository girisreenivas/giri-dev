import { Link } from "react-router";
import { PALETTES } from "../lib/preferences";
import { usePreferences } from "./usePreferences";

/** The sticky tmux-style status bar at the bottom of every page. */
export function StatusBar() {
  const { theme, palette, toggleTheme, cyclePalette } = usePreferences();
  const paletteLabel = PALETTES.find((p) => p.id === palette)!.label;
  return (
    <footer className="sticky bottom-0 z-10 flex flex-wrap items-center gap-x-4 gap-y-1 border-t border-border bg-card px-4 py-1.5 text-xs">
      <Link to="/" className="bg-primary px-1.5 text-primary-foreground">
        giri.dev
      </Link>
      <nav aria-label="Panes" className="flex gap-x-3 text-hl2">
        <Link to="/#whoami" className="hover:underline">0:whoami</Link>
        <Link to="/#writing" className="hover:underline">1:writing</Link>
        <Link to="/#projects" className="hover:underline">2:projects</Link>
        <Link to="/#roundups" className="hover:underline">3:log</Link>
      </nav>
      <span className="text-muted-foreground">
        Built by a software factory.{" "}
        <Link to="/factory" className="text-foreground underline underline-offset-4 hover:text-primary">
          See how.
        </Link>
      </span>
      <span className="hidden text-muted-foreground md:inline">keys: j/k · enter · t · p</span>
      <a href="/status.json" className="text-hl3 hover:underline" title="What's deployed: commit, time and work items">
        deployed {__BUILD__.deployedAt.slice(0, 10)} · {__BUILD__.shortSha}
      </a>
      <span className="ml-auto flex items-center gap-4">
        <button type="button" onClick={cyclePalette} className="flex items-center gap-1.5 text-muted-foreground hover:text-foreground" title="Switch to the next palette (p)">
          <span aria-hidden="true" className="flex gap-0.5">
            <i className="size-2 rounded-full bg-primary" />
            <i className="size-2 rounded-full bg-hl2" />
            <i className="size-2 rounded-full bg-hl3" />
          </span>
          palette: {paletteLabel}
        </button>
        <button type="button" onClick={toggleTheme} className="text-muted-foreground hover:text-foreground" title={`Switch to ${theme === "dark" ? "light" : "dark"} mode (t)`}>
          theme: [{theme}]
        </button>
      </span>
    </footer>
  );
}
