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
