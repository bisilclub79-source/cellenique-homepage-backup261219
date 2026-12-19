const path = require('path');
const { spawnSync } = require('child_process');

const ROOT_DIR = path.resolve(__dirname, '..', '..');
const targetArg = (process.argv[2] || 'all').trim();

const VALID_TARGETS = {
  all: ['sanbon', 'bangbae'],
  both: ['sanbon', 'bangbae'],
  sanbon: ['sanbon'],
  bangbae: ['bangbae'],
};

const branches = VALID_TARGETS[targetArg];
if (!branches) {
  console.error(`Invalid deploy target "${targetArg}". Expected one of: all, sanbon, bangbae`);
  process.exit(1);
}

function run(cmd, args) {
  const res = spawnSync(cmd, args, { cwd: ROOT_DIR, stdio: 'inherit', env: process.env });
  if (res.error || res.status !== 0) {
    process.exit(res.status || 1);
  }
}

for (const br of branches) {
  run('node', [path.join('scripts', 'generator', 'build-hosting.js'), '--branch', br]);
  run('python3', [path.join('scripts', 'validate', 'validate_dist.py'), '--branch', br]);
}

const onlySelector = branches.map((b) => `hosting:${b}`).join(',');
console.log(`Deploying validated targets (${onlySelector}) to Firebase project cellenique-sanbon...`);
run('npx', ['firebase-tools', 'deploy', '--only', onlySelector, '--project', 'cellenique-sanbon']);
