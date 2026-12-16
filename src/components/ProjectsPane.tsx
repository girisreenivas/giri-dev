import { Link } from "react-router";
import { hasDetails, projects, type Project } from "../content/projects";
import { EmptyLine, Pane } from "./Pane";
import { StatusTag } from "./StatusTag";

/** The 2:projects pane: one entry per project in data/projects.json, in file order. */
export function ProjectsPane({ className = "" }: { className?: string }) {
  return (
    <Pane title="2:projects" id="projects" className={className}>
      {projects.length === 0 ? (
        <EmptyLine>ls ~/projects: nothing here yet.</EmptyLine>
      ) : (
        <ul className="space-y-1">
          {projects.map((project) => (
            <li key={project.slug}>
              {hasDetails(project) ? (
                <Link data-nav-item to={`/projects/${project.slug}`} className="group -mx-1.5 block rounded px-1.5 py-1.5 hover:bg-muted focus:bg-muted">
                  <Entry project={project} linked />
                </Link>
              ) : (
                <div className="-mx-1.5 px-1.5 py-1.5">
                  <Entry project={project} />
                </div>
              )}
            </li>
          ))}
        </ul>
      )}
    </Pane>
  );
}

function Entry({ project, linked = false }: { project: Project; linked?: boolean }) {
  return (
    <>
      <StatusTag status={project.status} />{" "}
      <span className={`font-semibold ${linked ? "group-hover:text-primary" : ""}`}>{project.title}</span>
      {linked && <span className="ml-1 text-xs text-primary" aria-hidden="true">→</span>}
      <span className="block text-xs text-muted-foreground">{project.oneLiner}</span>
      {project.tags && project.tags.length > 0 && <span className="mt-0.5 block text-xs text-hl3">{project.tags.join(" · ")}</span>}
    </>
  );
}
