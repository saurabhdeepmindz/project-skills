/* review_dev_server.js - try the review comments locally, without Vercel (screen-mockups skill).
     REVIEW_LOCAL_DIR=/tmp/review REVIEW_KEY_CUSTOMER=c123 REVIEW_KEY_TEAM=t123 REVIEW_AI_MOCK=1 \
       node review_dev_server.js <site folder> [port]
   Serves the site folder and routes /api/review to the same function Vercel runs (api/review.js in the site, or the
   copy in the skill). Comments are written under REVIEW_LOCAL_DIR. */
const http = require('http'), fs = require('fs'), path = require('path');
const root = path.resolve(process.argv[2] || '.'); const port = +(process.argv[3] || 8790);
const fn = fs.existsSync(path.join(root, 'api', 'review.js')) ? path.join(root, 'api', 'review.js') : path.join(__dirname, '..', 'assets', 'review-api', 'api', 'review.js');
const handler = require(fn);
const TYPES = {'.html': 'text/html', '.js': 'text/javascript', '.jsx': 'text/babel', '.css': 'text/css', '.json': 'application/json', '.png': 'image/png', '.svg': 'image/svg+xml',
  '.woff2': 'font/woff2', '.pdf': 'application/pdf', '.csv': 'text/csv', '.jpg': 'image/jpeg'};
http.createServer((req, res) => {
  const u = new URL(req.url, 'http://localhost');
  if (u.pathname === '/api/review') {
    const chunks = []; req.on('data', c => chunks.push(c)); req.on('end', () => {
      req.query = Object.fromEntries(u.searchParams);
      const raw = Buffer.concat(chunks).toString('utf8');
      try { req.body = raw && /json/.test(req.headers['content-type'] || '') ? JSON.parse(raw) : raw; } catch (e) { req.body = {}; }
      Promise.resolve(handler(req, res)).catch(e => { res.statusCode = 500; res.end(String(e)); });
    });
    return;
  }
  let p = path.join(root, decodeURIComponent(u.pathname));
  if (!p.startsWith(root)) { res.statusCode = 403; return res.end(); }
  if (fs.existsSync(p) && fs.statSync(p).isDirectory()) p = path.join(p, 'index.html');
  fs.readFile(p, (e, b) => { if (e) { res.statusCode = 404; return res.end('not found'); } res.setHeader('content-type', TYPES[path.extname(p)] || 'application/octet-stream'); res.end(b); });
}).listen(port, () => console.log(`review dev server: http://localhost:${port}/ (site ${root}, function ${fn})`));
