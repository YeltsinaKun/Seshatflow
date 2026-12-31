import { copyFile, mkdir } from "node:fs/promises";
import { join } from "node:path";

await mkdir("static/vendor", { recursive: true });
await copyFile(
  "node_modules/htmx.org/dist/htmx.min.js",
  "static/vendor/htmx.min.js",
);

const fontPackages = [
  { name: "lora", weights: [600] },
  { name: "be-vietnam-pro", weights: [400, 500, 600, 700] },
  { name: "inter", weights: [400, 500, 600, 700] },
];
const fontSubsets = ["latin", "latin-ext", "vietnamese"];
const fontOutput = join("static", "css", "files");

await mkdir(fontOutput, { recursive: true });

for (const fontPackage of fontPackages) {
  for (const subset of fontSubsets) {
    for (const weight of fontPackage.weights) {
      const filename = `${fontPackage.name}-${subset}-${weight}-normal.woff2`;
      await copyFile(
        join("node_modules", "@fontsource", fontPackage.name, "files", filename),
        join(fontOutput, filename),
      );
    }
  }

  await copyFile(
    join("node_modules", "@fontsource", fontPackage.name, "LICENSE"),
    join(fontOutput, `LICENSE-${fontPackage.name}.txt`),
  );
}
