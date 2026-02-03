import { NextRequest } from "next/server";
import { proxyToBackend } from "@/lib/backend-proxy";

export async function GET(request: NextRequest) {
  const search = request.nextUrl.search;
  return proxyToBackend(request, `/api/templates${search}`);
}

export async function POST(request: NextRequest) {
  return proxyToBackend(request, "/api/templates");
}
