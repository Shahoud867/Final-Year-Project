// NFR-03: first contentful paint of the built interface within 3 s once the server is awake.
//
//   cp research/eval/measure_fcp.mjs apps/web/ && cd apps/web && node measure_fcp.mjs http://127.0.0.1:8044 [runs]
//
// Node resolves @playwright/test from the script's own folder, so copy the script into apps/web and run it there,
// against a server started with GRANITE_STATIC_DIR set to the built interface. Each run opens a fresh browser context (empty cache) and reads the browser's own
// first-contentful-paint entry; the script prints one JSON line with every value, the median and the maximum.
import { chromium } from "@playwright/test";

const base = process.argv[2] ?? "http://127.0.0.1:8044";
const runs = Number(process.argv[3] ?? 10);
const browser = await chromium.launch({ channel: process.env.CI ? undefined : "chrome" });
const values = [];
for (let i = 0; i < runs; i += 1) {
  const context = await browser.newContext();
  const page = await context.newPage();
  await page.goto(`${base}/#/`, { waitUntil: "load" });
  const fcp = await page.evaluate(
    () => new Promise((resolve) => {
      const done = (entries) => {
        const e = entries.find((x) => x.name === "first-contentful-paint");
        if (e) resolve(e.startTime);
      };
      done(performance.getEntriesByType("paint"));
      new PerformanceObserver((list) => done(list.getEntries())).observe({ type: "paint", buffered: true });
    }),
  );
  values.push(Math.round(fcp));
  await context.close();
}
await browser.close();
const sorted = [...values].sort((a, b) => a - b);
console.log(JSON.stringify({ runs, fcp_ms: values, median_ms: sorted[Math.floor(runs / 2)], max_ms: sorted[runs - 1], target_ms: 3000 }));
