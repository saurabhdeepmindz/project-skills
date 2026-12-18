// Password gate for the whole site. Set SITE_PASSWORD in the Vercel project (Settings > Environment Variables).
export const config = { matcher: ['/((?!favicon.ico).*)'] };

export default function middleware(request) {
  const expected = process.env.SITE_PASSWORD;
  const auth = request.headers.get('authorization');
  if (auth && expected) {
    const [scheme, encoded] = auth.split(' ');
    if (scheme === 'Basic' && encoded) {
      const decoded = atob(encoded);
      const idx = decoded.indexOf(':');
      const pass = idx >= 0 ? decoded.slice(idx + 1) : decoded;
      if (pass === expected) return;
    }
  }
  return new Response('Authentication required', {
    status: 401,
    headers: { 'WWW-Authenticate': 'Basic realm="Project Skills", charset="UTF-8"' },
  });
}
