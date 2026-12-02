import { defineConfig } from "cf/config";

export default defineConfig({
  worker: {
    name: "electric-propulsion-lab",
    compatibilityDate: "2026-12-02",
    workersDev: false,
    previewUrls: false,
  },
});
