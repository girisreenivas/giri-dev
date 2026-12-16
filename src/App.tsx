import { Route, Routes } from "react-router";
import { FactoryPage } from "./pages/FactoryPage";
import { Home } from "./pages/Home";
import { NotFound } from "./pages/NotFound";
import { PostPage } from "./pages/PostPage";
import { ProjectPage } from "./pages/ProjectPage";

/** Client routes. Extensionless paths reach here through the rewrite in vercel.json. */
export function App() {
  return (
    <Routes>
      <Route path="/" element={<Home />} />
      <Route path="/factory" element={<FactoryPage />} />
      <Route path="/projects/:slug" element={<ProjectPage />} />
      <Route path="/writing/:slug" element={<PostPage />} />
      <Route path="*" element={<NotFound />} />
    </Routes>
  );
}
