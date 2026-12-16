export type ProjectStatus = "Idea" | "Building" | "Live";

const color: Record<ProjectStatus, string> = {
  Idea: "text-status-idea",
  Building: "text-status-building",
  Live: "text-status-live",
};

export function StatusTag({ status }: { status: ProjectStatus }) {
  return <span className={`text-xs ${color[status]}`}>[{status.toLowerCase()}]</span>;
}
