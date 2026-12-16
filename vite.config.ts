import { execSync } from "node:child_process";
import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig, type Plugin } from "vite";

/** What this build is: Vercel's git variables, or the local checkout. */
function buildInfo() {
  const git = (args: string) => {
    try {
      return execSync(`git ${args}`, { encoding: "utf8", stdio: ["ignore", "pipe", "ignore"] }).trim();
    } catch {
      return "";
    }
  };
  const sha = process.env.VERCEL_GIT_COMMIT_SHA || git("rev-parse HEAD") || "unknown";
  const message = process.env.VERCEL_GIT_COMMIT_MESSAGE || git("log -1 --format=%B") || "";
  const workItems = [...new Set(message.match(/\bGD-\d+\b/g) ?? [])].sort(
    (a, b) => Number(a.slice(3)) - Number(b.slice(3)),
  );
  return {
    sha,
    shortSha: sha.slice(0, 7),
    deployedAt: new Date().toISOString(),
    environment: process.env.VERCEL_ENV || "local",
    workItems,
  };
}

const build = buildInfo();

/** Writes dist/status.json, so the factory can confirm what is live (GD-16). */
function deployStamp(): Plugin {
  return {
    name: "giri-dev-deploy-stamp",
    apply: "build",
    generateBundle() {
      this.emitFile({ type: "asset", fileName: "status.json", source: JSON.stringify(build, null, 2) + "\n" });
    },
  };
}

export default defineConfig({
  plugins: [react(), tailwindcss(), deployStamp()],
  define: { __BUILD__: JSON.stringify({ shortSha: build.shortSha, deployedAt: build.deployedAt }) },
  build: { outDir: "dist", sourcemap: false },
});
