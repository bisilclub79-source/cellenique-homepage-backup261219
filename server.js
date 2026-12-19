const express = require('express');
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const app = express();
const PORT = Number(process.env.PORT) || 3000;
const HOST = '0.0.0.0';
const ROOT_DIR = __dirname;
const BRANCHES_DIR = path.join(ROOT_DIR, 'branches');
const DIST_DIR = path.join(ROOT_DIR, 'dist');
const COOKIE_NAME = 'cellenique_preview_branch';

app.disable('x-powered-by');

function loadBranches() {
  const preferred = ['sanbon', 'bangbae'];
  if (!fs.existsSync(BRANCHES_DIR)) return [];
  const dirs = fs
    .readdirSync(BRANCHES_DIR, { withFileTypes: true })
    .filter((d) => d.isDirectory() && fs.existsSync(path.join(BRANCHES_DIR, d.name, 'config.json')))
    .map((d) => d.name)
    .sort();
  const ordered = [
    ...preferred.filter((id) => dirs.includes(id)),
    ...dirs.filter((id) => !preferred.includes(id)),
  ];
  return ordered.map((id) => {
    const cfg = JSON.parse(fs.readFileSync(path.join(BRANCHES_DIR, id, 'config.json'), 'utf8'));
    return {
      id,
      name: cfg.name || id,
      shortName: cfg.shortName || cfg.name || id,
      domain: cfg.domain || '',
    };
  });
}

function ensureBuilt(branches) {
  const missing = branches.some((b) => !fs.existsSync(path.join(DIST_DIR, b.id, 'index.html')));
  if (missing) {
    console.log('[preview] Building multi-branch dist output...');
    execFileSync(process.execPath, [path.join(ROOT_DIR, 'scripts', 'generator', 'build-hosting.js'), '--all'], {
      cwd: ROOT_DIR,
      stdio: 'inherit',
    });
  }
}

function parseCookies(header) {
  const out = {};
  if (!header) return out;
  for (const part of header.split(';')) {
    const idx = part.indexOf('=');
    if (idx < 0) continue;
    const k = part.slice(0, idx).trim();
    const v = part.slice(idx + 1).trim();
    try {
      out[k] = decodeURIComponent(v);
    } catch {
      out[k] = v;
    }
  }
  return out;
}

function detectPreferredBranch(req, branchIds) {
  const referer = req.headers.referer || '';
  try {
    const refPath = new URL(referer).pathname;
    const seg = refPath.split('/').filter(Boolean)[0];
    if (seg && branchIds.includes(seg)) return seg;
  } catch {
    // ignore malformed referer
  }
  const cookies = parseCookies(req.headers.cookie);
  if (cookies[COOKIE_NAME] && branchIds.includes(cookies[COOKIE_NAME])) {
    return cookies[COOKIE_NAME];
  }
  return branchIds[0] || 'sanbon';
}

function setBranchCookie(req, res, branchId) {
  const isHttps = req.secure || req.headers['x-forwarded-proto'] === 'https';
  const attrs = [
    `${COOKIE_NAME}=${encodeURIComponent(branchId)}`,
    'Path=/',
    'Max-Age=2592000',
    isHttps ? 'SameSite=None; Secure' : 'SameSite=Lax',
  ];
  res.setHeader('Set-Cookie', attrs.join('; '));
}

function buildPreviewInjection(branches, currentBranchId, currentPage) {
  const payload = JSON.stringify({
    branches,
    currentBranchId,
    currentPage,
    cookieName: COOKIE_NAME,
  }).replace(/</g, '\\u003c');

  return `
<!-- AI Studio / Local Preview Only (NEVER present in dist/ or Firebase Hosting) -->
<div id="cellenique-preview-bar" data-preview-only="true"></div>
<script data-preview-only="true">
(function () {
  var cfg = ${payload};
  var host = document.getElementById('cellenique-preview-bar');
  if (!host || !host.attachShadow) return;
  try { localStorage.setItem(cfg.cookieName, cfg.currentBranchId); } catch (e) {}
  var collapsed = false;
  try { collapsed = sessionStorage.getItem('cellenique_preview_collapsed') === '1'; } catch (e) {}

  var root = host.attachShadow({ mode: 'open' });
  var style = document.createElement('style');
  style.textContent = [
    ':host { all: initial; position: fixed; left: 16px; bottom: 18px; z-index: 2147483640; font-family: "Pretendard Variable", Pretendard, -apple-system, BlinkMacSystemFont, system-ui, sans-serif; }',
    '@media (max-width: 768px) { :host { left: 10px; bottom: 76px; } }',
    '.bar { display: inline-flex; align-items: center; gap: 6px; padding: 7px 10px; background: rgba(28, 22, 24, 0.94); color: #f9f5f0; border: 1px solid rgba(212, 185, 150, 0.38); box-shadow: 0 10px 28px rgba(0, 0, 0, 0.28); backdrop-filter: blur(8px); font-size: 12px; line-height: 1; }',
    '.tag { color: #d9bea0; font-weight: 600; letter-spacing: 0.02em; padding: 0 4px 0 2px; white-space: nowrap; }',
    '.btns { display: inline-flex; align-items: center; gap: 4px; flex-wrap: wrap; }',
    'button.br { appearance: none; border: 1px solid rgba(255, 255, 255, 0.18); background: rgba(255, 255, 255, 0.06); color: #e9e1da; padding: 6px 10px; font-size: 12px; font-weight: 600; cursor: pointer; transition: background 0.15s ease, color 0.15s ease, border-color 0.15s ease; white-space: nowrap; }',
    'button.br:hover { background: rgba(255, 255, 255, 0.15); color: #ffffff; }',
    'button.br.is-active { background: #7a2338; border-color: #c59b76; color: #ffffff; cursor: default; }',
    'button.toggle { appearance: none; border: 0; background: transparent; color: #cbbba8; padding: 4px 5px; font-size: 13px; cursor: pointer; line-height: 1; }',
    'button.toggle:hover { color: #ffffff; }',
    '.bar.is-collapsed .tag, .bar.is-collapsed .btns { display: none; }'
  ].join('\\n');

  var wrap = document.createElement('div');
  wrap.className = 'bar' + (collapsed ? ' is-collapsed' : '');
  wrap.setAttribute('role', 'region');
  wrap.setAttribute('aria-label', '미리보기 지점 전환 (개발 환경 전용)');

  var tag = document.createElement('span');
  tag.className = 'tag';
  tag.textContent = '미리보기';
  wrap.appendChild(tag);

  var btns = document.createElement('div');
  btns.className = 'btns';

  cfg.branches.forEach(function (b) {
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'br' + (b.id === cfg.currentBranchId ? ' is-active' : '');
    btn.textContent = b.shortName + ' 미리보기';
    btn.title = b.name + (b.domain ? ' (' + b.domain + ')' : '');
    if (b.id === cfg.currentBranchId) {
      btn.setAttribute('aria-current', 'true');
    } else {
      btn.addEventListener('click', function () {
        var page = cfg.currentPage && cfg.currentPage !== 'index.html' ? cfg.currentPage : '';
        var hash = window.location.hash || '';
        var nextUrl = '/' + b.id + '/' + page + (page ? '?from_switch=1' : '') + hash;
        document.cookie = cfg.cookieName + '=' + encodeURIComponent(b.id) + '; Path=/; Max-Age=2592000; SameSite=Lax';
        try { localStorage.setItem(cfg.cookieName, b.id); } catch (e) {}
        window.location.href = nextUrl;
      });
    }
    btns.appendChild(btn);
  });
  wrap.appendChild(btns);

  var toggle = document.createElement('button');
  toggle.type = 'button';
  toggle.className = 'toggle';
  function syncToggle() {
    toggle.textContent = collapsed ? '⇄ 지점전환' : '×';
    toggle.title = collapsed ? '지점 전환 바 펼치기' : '지점 전환 바 접기';
  }
  syncToggle();
  toggle.addEventListener('click', function () {
    collapsed = !collapsed;
    wrap.className = 'bar' + (collapsed ? ' is-collapsed' : '');
    syncToggle();
    try { sessionStorage.setItem('cellenique_preview_collapsed', collapsed ? '1' : '0'); } catch (e) {}
  });
  wrap.appendChild(toggle);

  root.appendChild(style);
  root.appendChild(wrap);
})();
</script>
`;
}

function sendPreviewHtml(req, res, branches, branchId, filePath, pageName, statusCode = 200) {
  const html = fs.readFileSync(filePath, 'utf8');
  const injection = buildPreviewInjection(branches, branchId, pageName);
  const idx = html.lastIndexOf('</body>');
  const payload = idx >= 0 ? html.slice(0, idx) + injection + html.slice(idx) : html + injection;
  setBranchCookie(req, res, branchId);
  res.status(statusCode);
  res.setHeader('Content-Type', 'text/html; charset=utf-8');
  res.setHeader('Cache-Control', 'no-store');
  return res.send(payload);
}

const initialBranches = loadBranches();
ensureBuilt(initialBranches);

// Expose preview status endpoint for health/debug checks
app.get('/__preview/branches', (_req, res) => {
  res.json({ branches: loadBranches() });
});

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

  const branches = loadBranches();
  const branchIds = branches.map((b) => b.id);

  // 1. Root '/' -> redirect to last selected branch (default: sanbon)
  if (cleanPath === '/' || cleanPath === '/index.html') {
    const preferred = detectPreferredBranch(req, branchIds);
    return res.redirect(302, `/${preferred}/`);
  }

  // 2. Root '/<branch>' without trailing slash -> redirect to '/<branch>/' so relative links resolve cleanly
  const bareBranch = cleanPath.slice(1);
  if (branchIds.includes(bareBranch)) {
    setBranchCookie(req, res, bareBranch);
    return res.redirect(302, `/${bareBranch}/`);
  }

  // 3. Branch-prefixed routes: '/<branch>/...'
  const segs = cleanPath.split('/').filter(Boolean);
  if (segs.length >= 1 && branchIds.includes(segs[0])) {
    const branchId = segs[0];
    const subPath = '/' + segs.slice(1).join('/');
    const branchDist = path.join(DIST_DIR, branchId);

    // '/<branch>/index.html' -> 301 '/<branch>/'
    if (subPath === '/index.html') {
      return res.redirect(301, `/${branchId}/`);
    }

    // '/<branch>/assets/...'
    if (subPath.startsWith('/assets/')) {
      const assetRel = subPath.slice(1);
      const assetFile = path.resolve(branchDist, assetRel);
      if (!assetFile.startsWith(path.join(branchDist, 'assets') + path.sep) || !fs.existsSync(assetFile) || !fs.statSync(assetFile).isFile()) {
        return res.status(404).end();
      }
      return res.sendFile(assetFile);
    }

    // '/<branch>/robots.txt' or '/<branch>/sitemap.xml'
    if (subPath === '/robots.txt' || subPath === '/sitemap.xml') {
      const crawlerFile = path.join(branchDist, subPath.slice(1));
      if (!fs.existsSync(crawlerFile)) return res.status(404).end();
      return res.sendFile(crawlerFile);
    }

    // '/<branch>/' or '/<branch>/<page>.html'
    if (subPath === '/' || /^\/[a-zA-Z0-9_-]+\.html$/.test(subPath)) {
      const pageName = subPath === '/' ? 'index.html' : subPath.slice(1);
      if (req.query && req.query.from_switch === '1') {
        const targetFile = path.join(branchDist, pageName);
        if (fs.existsSync(targetFile) && pageName !== '404.html') {
          return res.redirect(302, `/${branchId}/${pageName}`);
        }
        return res.redirect(302, `/${branchId}/`);
      }
      const htmlFile = path.join(branchDist, pageName);
      if (fs.existsSync(htmlFile) && pageName !== '404.html') {
        return sendPreviewHtml(req, res, branches, branchId, htmlFile, pageName, 200);
      }
      const notFoundFile = path.join(branchDist, '404.html');
      if (fs.existsSync(notFoundFile)) {
        return sendPreviewHtml(req, res, branches, branchId, notFoundFile, 'index.html', 404);
      }
      return res.status(404).end();
    }

    const notFoundFile = path.join(branchDist, '404.html');
    if (fs.existsSync(notFoundFile)) {
      return sendPreviewHtml(req, res, branches, branchId, notFoundFile, 'index.html', 404);
    }
    return res.status(404).end();
  }

  // 4. Fallback for root '/assets/...' or root '/<page>.html' or '/robots.txt' '/sitemap.xml'
  const preferred = detectPreferredBranch(req, branchIds);
  if (cleanPath.startsWith('/assets/')) {
    const branchDist = path.join(DIST_DIR, preferred);
    const assetFile = path.resolve(branchDist, cleanPath.slice(1));
    if (assetFile.startsWith(path.join(branchDist, 'assets') + path.sep) && fs.existsSync(assetFile) && fs.statSync(assetFile).isFile()) {
      return res.sendFile(assetFile);
    }
    return res.status(404).end();
  }
  if (cleanPath === '/robots.txt' || cleanPath === '/sitemap.xml' || /^\/[a-zA-Z0-9_-]+\.html$/.test(cleanPath)) {
    return res.redirect(302, `/${preferred}${cleanPath}`);
  }

  return next();
});

app.use((req, res) => {
  const branches = loadBranches();
  const branchIds = branches.map((b) => b.id);
  const preferred = detectPreferredBranch(req, branchIds);
  const notFoundFile = path.join(DIST_DIR, preferred, '404.html');
  if (fs.existsSync(notFoundFile)) {
    return sendPreviewHtml(req, res, branches, preferred, notFoundFile, 'index.html', 404);
  }
  return res.status(404).end();
});

app.listen(PORT, HOST, () => {
  console.log(`Cellenique multi-branch preview server running at http://${HOST}:${PORT}`);
  console.log(`  - Sanbon preview : http://${HOST}:${PORT}/sanbon/`);
  console.log(`  - Bangbae preview: http://${HOST}:${PORT}/bangbae/`);
});
