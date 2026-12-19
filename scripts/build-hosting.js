const fs = require('fs');
const path = require('path');
const { spawnSync } = require('child_process');

const ROOT_DIR = path.resolve(__dirname, '..');
const DIST_DIR = path.join(ROOT_DIR, 'dist');

function runPythonBuild() {
  const candidates = process.platform === 'win32' ? ['python', 'py', 'python3'] : ['python3', 'python'];
  for (const cmd of candidates) {
    const args = cmd === 'py' ? ['-3', 'build.py'] : ['build.py'];
    const result = spawnSync(cmd, args, {
      cwd: ROOT_DIR,
      env: process.env,
      stdio: 'inherit',
    });
    if (!result.error && result.status === 0) {
      return true;
    }
    if (!result.error && typeof result.status === 'number' && result.status !== 0) {
      process.exit(result.status);
    }
  }
  if (process.env.SITE_URL) {
    console.error('Error: Python 3 is required to rebuild HTML with SITE_URL.');
    process.exit(1);
  }
  console.warn('Warning: Python 3 not found; packaging pre-built HTML files.');
  return false;
}

function build404Html(indexHtml) {
  let out = indexHtml
    .replace(/<link[^>]*\brel=["']canonical["'][^>]*>\s*/gi, '')
    .replace(/<title>[\s\S]*?<\/title>/i, '<title>페이지를 찾을 수 없습니다 | 세레니끄 산본점</title>');
  if (/<meta[^>]*\bname=["']robots["'][^>]*>/i.test(out)) {
    out = out.replace(/<meta[^>]*\bname=["']robots["'][^>]*>/gi, '<meta name="robots" content="noindex, nofollow">');
  } else {
    out = out.replace('</head>', '<meta name="robots" content="noindex, nofollow">\n</head>');
  }
  return out;
}

function main() {
  runPythonBuild();

  fs.rmSync(DIST_DIR, { recursive: true, force: true });
  fs.mkdirSync(DIST_DIR, { recursive: true });

  const entries = fs.readdirSync(ROOT_DIR, { withFileTypes: true });
  let htmlCount = 0;

  for (const entry of entries) {
    if (!entry.isFile()) continue;
    if (/^[a-zA-Z0-9_-]+\.html$/.test(entry.name)) {
      fs.copyFileSync(path.join(ROOT_DIR, entry.name), path.join(DIST_DIR, entry.name));
      htmlCount += 1;
    }
  }

  for (const crawlerFile of ['robots.txt', 'sitemap.xml']) {
    const src = path.join(ROOT_DIR, crawlerFile);
    if (fs.existsSync(src)) {
      fs.copyFileSync(src, path.join(DIST_DIR, crawlerFile));
    }
  }

  const assetsSrc = path.join(ROOT_DIR, 'assets');
  if (fs.existsSync(assetsSrc)) {
    fs.cpSync(assetsSrc, path.join(DIST_DIR, 'assets'), { recursive: true });
  }

  const indexPath = path.join(DIST_DIR, 'index.html');
  if (fs.existsSync(indexPath) && !fs.existsSync(path.join(DIST_DIR, '404.html'))) {
    const indexHtml = fs.readFileSync(indexPath, 'utf8');
    fs.writeFileSync(path.join(DIST_DIR, '404.html'), build404Html(indexHtml), 'utf8');
  }

  console.log(`Prepared dist/ for Firebase Hosting (${htmlCount} HTML pages + assets).`);
}

main();
