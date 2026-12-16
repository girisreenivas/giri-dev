import data from "../../data/posts.json";

/** One post, as data/posts.json stores it (schema: scripts/schemas/posts.schema.json). */
export type Post = {
  slug: string;
  title: string;
  summary: string;
  date: string;
  type: "essay" | "artifact" | "roundup";
  tags?: string[];
};

const bodies = import.meta.glob<string>("../../content/writing/*.md", { query: "?raw", import: "default", eager: true });

function body(slug: string): string | undefined {
  return bodies[`../../content/writing/${slug}.md`];
}

export const posts = (data as Post[]).slice().sort((a, b) => b.date.localeCompare(a.date));

// A post without its Markdown file is a content bug. Logging it makes the
// browser check fail on every page, so it can't ship.
for (const post of posts) {
  if (body(post.slug) === undefined) console.error(`Post "${post.slug}" has no content/writing/${post.slug}.md`);
}

export const essays = posts.filter((p) => p.type !== "roundup");
export const roundups = posts.filter((p) => p.type === "roundup");

export function getPost(slug: string | undefined) {
  const post = posts.find((p) => p.slug === slug);
  if (!post) return undefined;
  const list = post.type === "roundup" ? roundups : essays;
  const i = list.indexOf(post);
  return { post, body: body(post.slug) ?? "", newer: list[i - 1], older: list[i + 1] };
}
