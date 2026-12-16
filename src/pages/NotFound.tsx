import { useEffect } from "react";
import { Link } from "react-router";

export function NotFound() {
  useEffect(() => {
    document.title = "Not found · giri.dev";
  }, []);
  return (
    <main id="main" className="site-main">
      <h1>Not found</h1>
      <p>
        There's nothing at this address. <Link to="/">Go home</Link>.
      </p>
    </main>
  );
}
