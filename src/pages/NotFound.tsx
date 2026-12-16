import { Link } from "react-router";
import { Layout } from "../components/Layout";
import { Pane } from "../components/Pane";

export function NotFound({ what = "page" }: { what?: string }) {
  return (
    <Layout title="Not found">
      <Pane title="404" className="lg:col-span-3">
        <h1 className="font-semibold text-primary">Not found</h1>
        <p className="mt-2">
          <span className="text-primary">$</span> No such {what} here.{" "}
          <Link to="/" className="underline underline-offset-4 hover:text-primary">
            cd ~
          </Link>
        </p>
      </Pane>
    </Layout>
  );
}
