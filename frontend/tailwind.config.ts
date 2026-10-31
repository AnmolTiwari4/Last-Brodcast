import type { Config } from "tailwindcss";
const config: Config = {
  content: ["./app/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: { extend: { colors: { archive: "#171716", sepia: "#c58a48" } } },
  plugins: [],
};
export default config;
