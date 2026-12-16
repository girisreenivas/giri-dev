import { Pane } from "../components/Pane";
import { Layout } from "../components/Layout";
import { ProjectsPane } from "../components/ProjectsPane";
import { RoundupPane, WritingPane } from "../components/WritingPanes";
import { site } from "../content/site";

export function Home() {
  return (
    <Layout>
      <Pane title="0:whoami" id="whoami" className="lg:col-span-1">
        <h1 className="font-semibold text-primary">{site.name}</h1>
        <p className="mt-2 leading-relaxed">
          {site.intro}
          <span className="cursor-blink ml-1" aria-hidden="true" />
        </p>
        <p className="mt-4 text-muted-foreground">{site.bio}</p>
        <p className="mt-4 flex flex-wrap gap-x-4 gap-y-1">
          {site.links.map((link) => (
            <a key={link.label} href={link.href} className="underline-offset-4 hover:text-primary hover:underline">
              {link.label}
            </a>
          ))}
        </p>
      </Pane>
      <WritingPane className="lg:col-span-2 lg:row-span-2" />
      <ProjectsPane />
      <RoundupPane className="lg:col-span-3" />
    </Layout>
  );
}
