import { NextRequest, NextResponse } from "next/server";
import { API_BASE_URL } from "../../lib/api";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function POST(request: NextRequest) {
  let body: unknown;
  try {
    body = await request.json();
  } catch {
    return NextResponse.json({ detail: "Request body must be valid JSON" }, { status: 400 });
  }

  if (typeof body !== "object" || body === null) {
    return NextResponse.json({ detail: "Request body must be an object" }, { status: 400 });
  }

  const { question, city } = body as Record<string, unknown>;
  if (typeof question !== "string" || typeof city !== "string") {
    return NextResponse.json({ detail: "Question and city are required" }, { status: 422 });
  }

  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/ask`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question, city }),
      cache: "no-store",
      signal: AbortSignal.timeout(100_000),
    });
    const data: unknown = await response.json();
    return NextResponse.json(data, { status: response.status });
  } catch {
    return NextResponse.json({ detail: "The history service is temporarily unavailable" }, { status: 502 });
  }
}
