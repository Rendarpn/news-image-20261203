// news-image-20261203: the entry image is drawn by build.py into entry.png.
// This program runs the drawing program, then copies the image to the output directory.
import { copyFileSync, existsSync, mkdirSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const here = dirname(fileURLToPath(import.meta.url));
const entry = join(here, "entry.png");

function runDraw(): boolean {
  for (const py of ["python3", "python"]) {
    try {
      execFileSync(py, [join(here, "build.py")], { cwd: here, stdio: "inherit" });
      return true;
    } catch {
      // try the next interpreter
    }
  }
  return false;
}

mkdirSync(outDir, { recursive: true });
if (!runDraw()) {
  console.error("build.py did not run; using the recorded entry.png");
}
if (!existsSync(entry)) {
  throw new Error("entry.png missing after build");
}
copyFileSync(entry, join(outDir, "entry.png"));
