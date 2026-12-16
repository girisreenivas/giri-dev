import { Link, useParams } from "react-router";
import { Layout } from "../components/Layout";
import { Pane } from "../components/Pane";
import { StatusTag } from "../components/StatusTag";
import { getProject } from "../content/projects";
import { NotFound } from "./NotFound";

function Section({ label, text }: { label: string; text?: string }) {
  if (!text) return null;
  return (
    <section className="mt-6">
      <h2 className="text-hl2">## {label}</h2>
      <p className="mt-2 max-w-[68ch] leading-relaxed">{text}</p>
    </section>
  );
}

/** /projects/:slug: one project from data/projects.json. */
export function ProjectPage() {
  const { slug } = useParams();
  const project = getProject(slug);
  if (!project) return <NotFound what="project" />;
  return (
    <Layout title={project.title}>
      <Pane title={`~/projects/${project.slug}`} className="lg:col-span-3">
        <p className="text-xs">
          <Link to="/#projects" className="text-muted-foreground underline-offset-4 hover:text-primary hover:underline">
            cd ..
          </Link>
        </p>
        <h1 className="mt-3 text-lg font-semibold text-primary">
          {project.title} <StatusTag status={project.status} />
        </h1>
        <p className="mt-2 max-w-[68ch] leading-relaxed">{project.oneLiner}</p>
        {project.tags && project.tags.length > 0 && <p className="mt-2 text-xs text-hl3">{project.tags.join(" · ")}</p>}
        <Section label="the problem" text={project.problem} />
        <Section label="what it does" text={project.whatItDoes} />
        <Section label="how it's built" text={project.howBuilt} />
        {project.links && project.links.length > 0 && (
          <section className="mt-6">
            <h2 className="text-hl2">## links</h2>
            <ul className="mt-2 space-y-1">
              {project.links.map((link) => (
                <li key={link.url}>
                  {link.url.startsWith("/") ? (
                    <Link data-nav-item to={link.url} className="text-primary underline underline-offset-4">
                      {link.label}
                    </Link>
                  ) : (
                    <a data-nav-item href={link.url} className="text-primary underline underline-offset-4">
                      {link.label}
                    </a>
                  )}
                </li>
              ))}
            </ul>
          </section>
        )}
      </Pane>
    </Layout>
  );
}
