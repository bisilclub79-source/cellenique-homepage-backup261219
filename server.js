const express = require('express');
const path = require('path');

const app = express();
const PORT = Number(process.env.PORT) || 3000;
const HOST = '0.0.0.0';
const ROOT_DIR = __dirname;

app.disable('x-powered-by');

// Serve static assets folder
app.use('/assets', express.static(path.join(ROOT_DIR, 'assets')));
app.use('/assets', (_req, res) => res.status(404).end());

// Explicit allowlist for crawler files, without exposing project sources.
for (const file of ['robots.txt', 'sitemap.xml']) {
  app.get('/' + file, (_req, res) => res.sendFile(path.join(ROOT_DIR, file)));
}
app.get('/index.html', (req, res) => {
  const query = req.originalUrl.indexOf('?');
  res.redirect(301, '/' + (query < 0 ? '' : req.originalUrl.slice(query)));
});

// Allow only root and .html pages from the project root
app.use((req, res, next) => {
  if (req.method !== 'GET' && req.method !== 'HEAD') {
    return res.status(405).end();
  }
  let cleanPath;
  try {
    cleanPath = decodeURIComponent(req.path);
  } catch {
    return res.status(400).end();
  }
  if (cleanPath === '/' || /^\/[a-zA-Z0-9_-]+\.html$/.test(cleanPath)) {
    return next();
  }
  return res.status(404).sendFile(path.join(ROOT_DIR, 'index.html'));
});

app.use(express.static(ROOT_DIR, { dotfiles: 'ignore', index: 'index.html' }));

app.listen(PORT, HOST, () => {
  console.log(`Server running at http://${HOST}:${PORT}`);
});
