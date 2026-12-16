import { Route, Routes } from "react-router";
import { Home } from "./pages/Home";
import { NotFound } from "./pages/NotFound";
import { PostPage } from "./pages/PostPage";
import { ProjectPage } from "./pages/ProjectPage";

/** Client routes. Feature work items add /projects/:slug, /writing/:slug and /factory. */
export function App() {
  return (
    <Routes>
      <Route path="/" element={<Home />} />
      <Route path="/projects/:slug" element={<ProjectPage />} />
      <Route path="/writing/:slug" element={<PostPage />} />
      <Route path="*" element={<NotFound />} />
    </Routes>
  );
}
