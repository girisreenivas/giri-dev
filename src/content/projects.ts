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

export function getProject(slug: string | undefined): Project | undefined {
  return projects.find((p) => p.slug === slug);
}
