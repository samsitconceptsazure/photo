// ESLint 10 + compatible direct Next and typescript-eslint plugins.
// Avoid deprecated ESLint 9 and older React/import plugins with incompatible peers.
import { defineConfig, globalIgnores } from "eslint/config";
import nextPlugin from "@next/eslint-plugin-next";
import tseslint from "typescript-eslint";
export default defineConfig([
  ...tseslint.configs.recommended.map(config => ({ ...config, files: ["**/*.ts", "**/*.tsx"] })),
  { files: ["**/*.ts", "**/*.tsx"], plugins: { "@next/next": nextPlugin },
    rules: { ...nextPlugin.configs.recommended.rules, ...nextPlugin.configs["core-web-vitals"].rules }},
  { files: ["**/*.mjs"], rules: { "no-unreachable": "error", "no-duplicate-case": "error", "no-debugger": "error" }},
  globalIgnores([".next/**", "out/**", "build/**", "next-env.d.ts"]),
]);
