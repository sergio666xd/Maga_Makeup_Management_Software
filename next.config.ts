import type { NextConfig } from "next";

// En local, /api/* se reenvía a FastAPI (uvicorn en :8000, `pnpm dev:api`).
// En Vercel no hace falta: vercel.json envía /api/* a la función Python api/index.py.
const API_LOCAL = "http://127.0.0.1:8000";

const nextConfig: NextConfig = {
  cacheComponents: true,
  partialPrefetching: true,
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
  async rewrites() {
    if (process.env.NODE_ENV !== "development") return [];
    return [{ source: "/api/:path*", destination: `${API_LOCAL}/api/:path*` }];
  },
};

export default nextConfig;
