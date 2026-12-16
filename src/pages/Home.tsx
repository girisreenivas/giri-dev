/** Skeleton home page. The panes design replaces it (GD-14). */
export function Home() {
  return (
    <>
      <header className="site-header">
        <h1>giri.dev</h1>
        <p className="tagline">Things I build with AI.</p>
      </header>
      <main id="main">
        <section aria-labelledby="projects-heading">
          <h2 id="projects-heading">Projects</h2>
          <p>The project gallery is on its way.</p>
        </section>
      </main>
      <footer className="site-footer">
        <p>Built by a software factory of people and agents.</p>
      </footer>
    </>
  );
}
