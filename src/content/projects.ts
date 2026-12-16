import data from "../../data/projects.json";
import type { ProjectStatus } from "../components/StatusTag";

/** One project, as data/projects.json stores it (schema: scripts/schemas/projects.schema.json). */
export type Project = {
  title: string;
  slug: string;
  oneLiner: string;
  status: ProjectStatus;
  tags?: string[];
  links?: { label: string; url: string }[];
  problem?: string;
  whatItDoes?: string;
  howBuilt?: string;
};

export const projects = data as Project[];

/** A project gets its own page, and a link from the pane, only when it has something to say beyond its one-liner. */
export function hasDetails(project: Project): boolean {
  return Boolean(project.problem || project.whatItDoes || project.howBuilt || project.links?.length);
}

export function getProject(slug: string | undefined): Project | undefined {
  const project = projects.find((p) => p.slug === slug);
  return project && hasDetails(project) ? project : undefined;
}
