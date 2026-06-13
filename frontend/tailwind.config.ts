import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}", "./lib/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#172026",
        panel: "#f7f4ed",
        line: "#d7d2c8",
        action: "#1c6b61",
        risk: "#a33b3b"
      }
    }
  },
  plugins: []
};

export default config;
