const configuredHost = process.env.API_URL ?? process.env.NEXT_PUBLIC_API_URL;

export const API_BASE_URL = (configuredHost
  ? configuredHost.startsWith("http")
    ? configuredHost
    : `https://${configuredHost}`
  : "http://localhost:8000").replace(/\/+$/, "");
