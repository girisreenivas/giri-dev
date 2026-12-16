import { Layout } from "../components/Layout";
import { EmptyLine, Pane } from "../components/Pane";
import { JIRA_BROWSE, openToMerged, shipped } from "../content/factory";

const riskColor = { low: "text-status-live", medium: "text-status-building", high: "text-primary" } as const;

/** /factory: every shipped work item, newest first, from data/factory.json. */
export function FactoryPage() {
  return (
    <Layout title="How this site was built">
      <Pane title="~/factory.log" className="lg:col-span-3">
        <h1 className="font-semibold text-primary">How this site was built</h1>
        <p className="mt-2 max-w-[68ch] leading-relaxed">
          Every change starts as a Jira work item. A coding agent builds it and opens a pull request, five checks grade it, and
          the riskier the change, the more a person reviews it before it ships. Each row is one shipped work item.
        </p>
        {shipped.length === 0 ? (
          <div className="mt-6">
            <EmptyLine>tail factory.log: nothing shipped yet.</EmptyLine>
          </div>
        ) : (
          <div className="mt-6 overflow-x-auto" tabIndex={0} role="region" aria-label="Shipped work items (scrolls sideways on small screens)">
            <table className="w-full min-w-[40rem] border-collapse text-left text-xs">
              <caption className="sr-only">Shipped work items, newest first</caption>
              <thead className="text-hl2">
                <tr className="border-b border-border">
                  <th scope="col" className="py-2 pr-4 font-normal">item</th>
                  <th scope="col" className="py-2 pr-4 font-normal">summary</th>
                  <th scope="col" className="py-2 pr-4 font-normal">agent</th>
                  <th scope="col" className="py-2 pr-4 font-normal">reviewer</th>
                  <th scope="col" className="py-2 pr-4 font-normal">risk</th>
                  <th scope="col" className="py-2 font-normal">PR open → merged</th>
                </tr>
              </thead>
              <tbody>
                {shipped.map((item) => (
                  <tr key={item.key} className="border-b border-border align-top">
                    <td className="whitespace-nowrap py-2 pr-4">
                      <a data-nav-item href={`${JIRA_BROWSE}${item.key}`} className="text-primary underline underline-offset-4">
                        {item.key}
                      </a>
                    </td>
                    <td className="py-2 pr-4">{item.summary}</td>
                    <td className="py-2 pr-4 text-muted-foreground">{item.agent}</td>
                    <td className="py-2 pr-4 text-muted-foreground">{item.reviewer}</td>
                    <td className={`py-2 pr-4 ${riskColor[item.risk]}`}>{item.risk}</td>
                    <td className="whitespace-nowrap py-2 text-hl3">{openToMerged(item)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Pane>
    </Layout>
  );
}
