import { marked } from "marked";
import { useMemo } from "react";
import { Link, useParams } from "react-router";
import { Layout } from "../components/Layout";
import { Pane } from "../components/Pane";
import { getPost } from "../content/posts";
import { NotFound } from "./NotFound";

/** /writing/:slug: a post's Markdown body from content/writing/<slug>.md. */
export function PostPage() {
  const { slug } = useParams();
  const found = getPost(slug);
  // Posts are written by Giri and reviewed in pull requests, so their HTML is trusted.
  const html = useMemo(() => (found ? (marked.parse(found.body, { async: false }) as string) : ""), [found]);
  if (!found) return <NotFound what="post" />;
  const { post, newer, older } = found;
  return (
    <Layout title={post.title}>
      <Pane title={`~/writing/${post.slug}.md`} className="lg:col-span-3">
        <p className="text-xs">
          <Link to={post.type === "roundup" ? "/#roundups" : "/#writing"} className="text-muted-foreground underline-offset-4 hover:text-primary hover:underline">
            cd ..
          </Link>
        </p>
        <h1 className="mt-3 text-lg font-semibold text-primary">{post.title}</h1>
        <p className="mt-1 text-xs">
          <span className="text-hl3">{post.date}</span>
          {post.tags && post.tags.length > 0 && <span className="text-hl2"> · {post.tags.map((t) => `#${t}`).join(" ")}</span>}
        </p>
        <article className="prose-article mt-6" dangerouslySetInnerHTML={{ __html: html }} />
        <nav aria-label="More posts" className="mt-10 flex flex-wrap justify-between gap-4 border-t border-border pt-4 text-xs">
          {newer ? <Link data-nav-item to={`/writing/${newer.slug}`} className="hover:text-primary">← {newer.title}</Link> : <span />}
          {older && <Link data-nav-item to={`/writing/${older.slug}`} className="hover:text-primary">{older.title} →</Link>}
        </nav>
      </Pane>
    </Layout>
  );
}
