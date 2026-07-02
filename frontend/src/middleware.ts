import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";

export function middleware(request: NextRequest) {
  const token = request.cookies.get("token")?.value;
  // This is a simple middleware. For robust production, use NextAuth or verify JWT directly.
  if (request.nextUrl.pathname.startsWith('/dashboard') && !token) {
    // In our client-side setup, the token is in localStorage, so server middleware might not see it unless sent as cookie.
    // For this implementation, we will skip hard redirect here and handle it client-side.
    return NextResponse.next();
  }
  return NextResponse.next();
}
