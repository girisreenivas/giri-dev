import type { ReactNode } from "react";

/** A tmux-style bordered pane with its title set into the top border. */
export function Pane({ title, id, className = "", children }: { title: string; id?: string; className?: string; children: ReactNode }) {
  const headingId = id ? `${id}-title` : undefined;
  return (
    <section id={id} aria-labelledby={headingId} className={`relative min-w-0 rounded border border-border p-4 pt-5 ${className}`}>
      <h2 id={headingId} className="absolute -top-2.5 left-3 bg-background px-1.5 text-xs text-hl2">
        {title}
      </h2>
      {children}
    </section>
  );
}

/** What a pane says when it has nothing to list yet. */
export function EmptyLine({ children }: { children: ReactNode }) {
  return (
    <p className="text-muted-foreground">
      <span className="text-primary">$</span> {children}
    </p>
  );
}
