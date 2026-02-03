import { NextRequest, NextResponse } from "next/server";

const BACKEND_URL = process.env.BACKEND_URL || "http://localhost:8000";

export async function proxyToBackend(
  request: NextRequest,
  backendPath: string,
): Promise<NextResponse> {
  const url = `${BACKEND_URL}${backendPath}`;
  const headers = new Headers();

  for (const [key, value] of request.headers.entries()) {
    if (key.toLowerCase() === "host") continue;
    headers.set(key, value);
  }

  const init: RequestInit = {
    method: request.method,
    headers,
  };

  if (request.method !== "GET" && request.method !== "HEAD") {
    const contentType = request.headers.get("content-type") || "";
    if (contentType.includes("multipart/form-data")) {
      init.body = await request.arrayBuffer();
    } else {
      init.body = await request.text();
    }
  }

  try {
    const backendResponse = await fetch(url, init);

    const responseHeaders = new Headers();
    const skipHeaders = new Set(["transfer-encoding", "connection", "content-length"]);
    for (const [key, value] of backendResponse.headers.entries()) {
      if (skipHeaders.has(key.toLowerCase())) continue;
      responseHeaders.set(key, value);
    }

    const body = await backendResponse.arrayBuffer();

    return new NextResponse(body, {
      status: backendResponse.status,
      headers: responseHeaders,
    });
  } catch {
    return NextResponse.json(
      { detail: "Backend service unavailable" },
      { status: 502 },
    );
  }
}
