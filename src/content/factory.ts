import data from "../../data/factory.json";

/** One shipped work item, as data/factory.json stores it (schema: scripts/schemas/factory.schema.json). */
export type Shipped = {
  key: string;
  summary: string;
  agent: string;
  reviewer: string;
  risk: "low" | "medium" | "high";
  prOpened: string;
  prMerged: string;
};

export const JIRA_BROWSE = "https://giri-sreenivas.atlassian.net/browse/";

export const shipped = (data as Shipped[]).slice().sort((a, b) => b.prMerged.localeCompare(a.prMerged));

/** Time from pull request opened to merged, such as "17h 43m". */
export function openToMerged(item: Shipped): string {
  const minutes = Math.max(0, Math.round((Date.parse(item.prMerged) - Date.parse(item.prOpened)) / 60000));
  const days = Math.floor(minutes / 1440);
  const hours = Math.floor((minutes % 1440) / 60);
  const mins = minutes % 60;
  return [days && `${days}d`, (days || hours) && `${hours}h`, `${mins}m`].filter(Boolean).join(" ");
}
