// Build the four public documentation routes for this fork's GitHub Pages site.
// Keep the original Next.js site, credentials, forms and auth handlers out of the export.
import { cpSync, mkdirSync, mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { resolve } from "node:path";
import { fileURLToPath } from "node:url";

process.chdir(fileURLToPath(new URL(".", import.meta.url)));
const basePath = "/third-and-manageable-website";
const site = "https://thirdmanageable.com";
const pages = ["support", "privacy", "terms", "account-deletion"];
mkdirSync("build", { recursive: true });
const dir = mkdtempSync(resolve("build", "help-"));
const put = (file, data) => writeFileSync(resolve(dir, file), data);
for (const file of [
  "tsconfig.json", "postcss.config.mjs", "public/third-and-manageable-logo.png",
  "src/app/globals.css",
  "src/components/StoreButtons.tsx",
]) cpSync(file, resolve(dir, file));
for (const name of ["icon.png", "apple-icon.png", "favicon.ico"]) {
  cpSync("src/app/" + name, resolve(dir, "public", name));
}
put("next.config.mjs", "export default " + JSON.stringify({
  output: "export", basePath, trailingSlash: true, images: { unoptimized: true },
}) + ";\n");
put("src/app/page.tsx", 'export { default, metadata } from "./support/page";\n');

for (const file of [
  "src/components/Navbar.tsx", "src/components/Footer.tsx", "src/app/layout.tsx",
  ...pages.map(name => "src/app/" + name + "/page.tsx"),
]) {
  mkdirSync(resolve(dir, file, ".."), { recursive: true });
  let source = readFileSync(file, "utf8");
  // Only these four routes exist here. Send marketing and review links to the main website.
  source = source.replace(/(["'])(\/(?:app|spaces|reviews|merch|community)?|#download)\1/g,
    (_, quote, path) => quote + site + (path === "#download" ? "/" : "") + path + quote);
  source = source.replaceAll('"/third-and-manageable-logo.png"', '"' + basePath + '/third-and-manageable-logo.png"');
  // The Next.js Link component applies basePath. Plain anchors need the prefix explicitly.
  if (file.endsWith("privacy/page.tsx")) {
    source = source.replace('href="/account-deletion"', 'href="' + basePath + '/account-deletion/"');
  }
  if (file.endsWith("Navbar.tsx")) {
    source = source.replace(/(<motion\.a\s+key=\{link.name\}\s+)href=\{link.href\}/,
      '$1href={link.href === "/support" ? "' + basePath + '/support/" : link.href}');
  }
  if (file.endsWith("layout.tsx")) {
    source = source.replaceAll('"/icon.png"', '"' + basePath + '/icon.png"')
      .replaceAll('"/apple-icon.png"', '"' + basePath + '/apple-icon.png"');
  }
  put(file, source);
}

execFileSync(process.execPath, [resolve("node_modules/next/dist/bin/next"), "build", "--webpack"],
  { cwd: dir, stdio: "inherit" });
put("out/.nojekyll", "");
console.log("GitHub Pages publish directory", resolve(dir, "out"));
