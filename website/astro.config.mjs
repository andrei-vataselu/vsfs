// @ts-check
import { defineConfig } from "astro/config";
import starlight from "@astrojs/starlight";

// Base path and site are configurable so the same project can be built for the
// versioned GitHub Pages layout (e.g. DOCS_BASE=/Version-Shift-Forecasting-System/latest).
const base = process.env.DOCS_BASE ?? "/";
const site = process.env.DOCS_SITE ?? "https://andrei-vataselu.github.io";

export default defineConfig({
  site,
  base,
  integrations: [
    starlight({
      title: "VSFS CLI",
      description: "CLI for schema and API impact intelligence.",
      social: [
        {
          icon: "github",
          label: "GitHub",
          href: "https://github.com/andrei-vataselu/vsfs",
        },
      ],
      sidebar: [
        { label: "Overview", link: "/" },
        { label: "Command status", link: "/status/" },
        { label: "Commands", items: [{ autogenerate: { directory: "commands" } }] },
        { label: "Domains", items: [{ autogenerate: { directory: "domains" } }] },
      ],
    }),
  ],
});
