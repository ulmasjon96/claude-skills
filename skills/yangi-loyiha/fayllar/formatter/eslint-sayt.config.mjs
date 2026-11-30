// ESLint: brauzer uchun oddiy JS (sayt). Kerakli paketlar: eslint @eslint/js globals
import js from "@eslint/js";
import { defineConfig, globalIgnores } from "eslint/config";
import globals from "globals";

export default defineConfig([
  globalIgnores(["node_modules/", "vendor/", "dist/"]),
  {
    files: ["**/*.{js,mjs}"],
    plugins: { js },
    extends: ["js/recommended"],
    languageOptions: { ecmaVersion: "latest", sourceType: "module", globals: globals.browser },
  },
  // .cjs: Node'da ishlaydigan config fayllar (tailwind.config.cjs, postcss.config.cjs)
  {
    files: ["**/*.cjs"],
    plugins: { js },
    extends: ["js/recommended"],
    languageOptions: { ecmaVersion: "latest", sourceType: "commonjs", globals: globals.node },
  },
]);
