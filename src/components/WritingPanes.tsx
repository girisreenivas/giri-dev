import { Link } from "react-router";
import { essays, roundups } from "../content/posts";
import { EmptyLine, Pane } from "./Pane";

/** The 1:writing pane: essays and artifacts, newest first. */
export function WritingPane({ className = "" }: { className?: string }) {
  return (
    <Pane title="1:writing" id="writing" className={className}>
      {essays.length === 0 ? (
        <EmptyLine>ls ~/writing: no posts yet. The first one is on its way.</EmptyLine>
      ) : (
        <ul className="divide-y divide-border">
          {essays.map((post) => (
            <li key={post.slug}>
              <Link data-nav-item to={`/writing/${post.slug}`} className="group grid grid-cols-[6rem_1fr] gap-x-3 py-3 hover:bg-muted focus:bg-muted">
                <span className="text-hl3">{post.date.slice(2)}</span>
                <span>
                  <span className="font-semibold group-hover:text-primary">{post.title}</span>
                  {post.type === "artifact" && <span className="ml-2 text-xs text-muted-foreground">[artifact]</span>}
                  <span className="block text-muted-foreground">{post.summary}</span>
                  {post.tags && post.tags.length > 0 && <span className="mt-1 block text-xs text-hl2">{post.tags.map((t) => `#${t}`).join(" ")}</span>}
                </span>
              </Link>
            </li>
          ))}
        </ul>
      )}
    </Pane>
  );
}

/** The 3:roundup.log pane: weekly roundups, newest first. */
export function RoundupPane({ className = "" }: { className?: string }) {
  return (
    <Pane title="3:roundup.log" id="roundups" className={className}>
      {roundups.length === 0 ? (
        <EmptyLine>tail roundup.log: empty. Weekly roundups start once the roundup project ships.</EmptyLine>
      ) : (
        roundups.map((post) => (
          <Link data-nav-item key={post.slug} to={`/writing/${post.slug}`} className="flex gap-3 py-0.5 hover:text-primary">
            <span className="shrink-0 text-hl3">[{post.date.slice(5)}]</span>
            <span className="truncate">
              {post.title}: <span className="text-muted-foreground">{post.summary}</span>
            </span>
          </Link>
        ))
      )}
    </Pane>
  );
}
