import svelte from "@astrojs/svelte";
import { defineConfig } from "astro/config";

export default defineConfig({
  site: "https://gunfinger.razorjack.net",
  integrations: [svelte()],
  devToolbar: { enabled: false },
  // The paper, the findings, the figure data and the audio excerpt are read from docs/.
  vite: { server: { fs: { allow: [".."] } } },
});
