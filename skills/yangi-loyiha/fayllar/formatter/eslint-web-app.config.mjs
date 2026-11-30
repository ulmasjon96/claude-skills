// ESLint: React + TypeScript frontend. Kerakli paketlar: eslint @eslint/js globals typescript-eslint
// Vite shabloni o'zining eslint.config.js faylini yaratsa, ikkalasidan bittasini qoldiring.
import js from "@eslint/js";
import { defineConfig, globalIgnores } from "eslint/config";
import globals from "globals";
import tseslint from "typescript-eslint";

export default defineConfig([
  globalIgnores(["node_modules/", "dist/", "coverage/"]),
  {
    files: ["**/*.{js,jsx,ts,tsx}"],
    plugins: { js },
    extends: ["js/recommended"],
    languageOptions: { globals: globals.browser },
  },
  tseslint.configs.recommended,
]);
