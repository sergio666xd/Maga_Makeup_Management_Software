import { NextResponse, type NextRequest } from "next/server";

/** Same name as COOKIE_NAME in backend/security/tokens.py. */
const SESSION_COOKIE = "maga_session";
const LOGIN_PATH = "/login";

/**
 * Redirects based on the session cookie: without it, the panel goes to /login; with it,
 * /login goes to the home page. This is only for navigation: the API decides whether the
 * session is valid (FastAPI checks the token on every request; ADR 0003). If the cookie
 * expired, /api/me answers 401 and the panel logs out.
 */
export function proxy(request: NextRequest) {
  const onLogin = request.nextUrl.pathname === LOGIN_PATH;
  const hasCookie = request.cookies.has(SESSION_COOKIE);

  if (!hasCookie && !onLogin) {
    const target = request.nextUrl.pathname + request.nextUrl.search;
    const url = new URL(LOGIN_PATH, request.url);
    if (target !== "/") url.searchParams.set("next", target);
    return NextResponse.redirect(url);
  }
  if (hasCookie && onLogin) return NextResponse.redirect(new URL("/", request.url));
  return NextResponse.next();
}

export const config = {
  // Everything except the API, Next's files and public/ assets.
  matcher: ["/((?!api/|_next/|icon\\.svg|favicon\\.ico|.*\\.(?:svg|png|jpg|jpeg|webp|ico)$).*)"],
};
