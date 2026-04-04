/**
 * PTGC Auth Worker — BMH Solutions LLC
 * Checks email against D1 SQLite allowed_emails table
 * Deployed to Cloudflare Workers
 */

const CORS_HEADERS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'GET, OPTIONS',
  'Content-Type': 'application/json',
};

export default {
  async fetch(request, env) {
    if (request.method === 'OPTIONS') {
      return new Response(null, { headers: CORS_HEADERS });
    }

    const url    = new URL(request.url);
    const action = url.searchParams.get('action');
    const email  = (url.searchParams.get('email') || '').trim().toLowerCase();

    if (action !== 'check' || !email) {
      return new Response(JSON.stringify({ authorized: false, error: 'Invalid request' }), { headers: CORS_HEADERS });
    }

    try {
      const row = await env.DB.prepare(
        'SELECT 1 FROM allowed_emails WHERE email = ?'
      ).bind(email).first();

      return new Response(JSON.stringify({ authorized: !!row }), { headers: CORS_HEADERS });
    } catch (err) {
      return new Response(JSON.stringify({ authorized: false, error: err.message }), { headers: CORS_HEADERS, status: 500 });
    }
  }
};
