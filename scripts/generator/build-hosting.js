const path = require('path');
const { spawnSync } = require('child_process');

const ROOT_DIR = path.resolve(__dirname, '..', '..');
const PY_SCRIPT = path.join(ROOT_DIR, 'scripts', 'generator', 'build_site.py');

function runPythonBuild(cliArgs) {
  const candidates = process.platform === 'win32' ? ['python', 'py', 'python3'] : ['python3', 'python'];
  for (const cmd of candidates) {
    const args = cmd === 'py' ? ['-3', PY_SCRIPT, ...cliArgs] : [PY_SCRIPT, ...cliArgs];
    const result = spawnSync(cmd, args, {
      cwd: ROOT_DIR,
      env: process.env,
      stdio: 'inherit',
    });
    if (!result.error && result.status === 0) {
      return;
    }
    if (!result.error && typeof result.status === 'number' && result.status !== 0) {
      process.exit(result.status);
    }
  }
  console.error('Error: Python 3 is required to build Cellenique branch static files.');
  process.exit(1);
}

runPythonBuild(process.argv.slice(2));
