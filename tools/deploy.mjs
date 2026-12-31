import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const OWNER = 'KASLIKULAK';
let REPO = 'apex-moto';
const ROOT = path.resolve('moto-racer');
const DEPLOY_FILES = [
  'index.html',
  'data.js',
  'models.js',
  '.nojekyll',
  'README.md',
  'tools/bike_generator.py',
  'tools/check-glb.mjs',
  'tools/build-models.ps1',
  'tools/deploy.mjs',
];

function gh(args, opts = {}) {
  const isWin = process.platform === 'win32';
  const bin = isWin ? 'gh.cmd' : 'gh';
  return execFileSync(bin, args, {
    encoding: 'utf8',
    maxBuffer: 50 * 1024 * 1024,
    shell: isWin,
    ...opts,
  });
}

function ghJson(endpoint, method = 'GET', bodyObj = null) {
  const args = ['api', endpoint, '-X', method];
  let tmp = null;
  try {
    if (bodyObj !== null) {
      const tmpDir = process.env.APEX_TMP || os.tmpdir();
      tmp = path.join(tmpDir, `apexmoto_${Date.now()}_${Math.random().toString(36).slice(2)}.json`);
      fs.writeFileSync(tmp, JSON.stringify(bodyObj), 'utf8');
      args.push('--input', process.platform === 'win32' ? `"${tmp}"` : tmp);
    }
    const out = gh(args);
    return out.trim() ? JSON.parse(out) : null;
  } finally {
    if (tmp && fs.existsSync(tmp)) fs.unlinkSync(tmp);
  }
}

function tryGhJson(endpoint) {
  try {
    return { ok: true, data: ghJson(endpoint) };
  } catch (err) {
    const msg = String(err.stderr || err.stdout || err.message || '');
    return { ok: false, msg };
  }
}

// 1. Check / create repo
let repoInfo = tryGhJson(`repos/${OWNER}/${REPO}`);
if (repoInfo.ok) {
  // Check if unrelated repo (has index.html without APEX MOTO)
  const existingIdx = tryGhJson(`repos/${OWNER}/${REPO}/contents/index.html`);
  if (existingIdx.ok && existingIdx.data && existingIdx.data.content) {
    const txt = Buffer.from(existingIdx.data.content, 'base64').toString('utf8');
    if (!txt.includes('APEX MOTO')) {
      REPO = 'apex-moto-racer';
      console.log(`Switching repo name to ${REPO} because apex-moto appears unrelated.`);
      repoInfo = tryGhJson(`repos/${OWNER}/${REPO}`);
    }
  }
}

if (!repoInfo.ok) {
  console.log(`Creating public repo ${OWNER}/${REPO}...`);
  gh(['repo', 'create', REPO, '--public', '--description', '"APEX MOTO - 3D motosiklet yaris oyunu"']);
  repoInfo = tryGhJson(`repos/${OWNER}/${REPO}`);
  if (!repoInfo.ok) throw new Error(`Failed to verify created repo: ${repoInfo.msg}`);
}

const branch = repoInfo.data.default_branch || 'main';
console.log(`Target repo: ${OWNER}/${REPO} (branch=${branch})`);

// 2. Ensure repo is not empty (create README.md via Contents API if ref missing)
let refRes = tryGhJson(`repos/${OWNER}/${REPO}/git/refs/heads/${branch}`);
if (!refRes.ok) {
  console.log('Repo is empty — seeding README.md via Contents API...');
  const readmeB64 = fs.readFileSync(path.join(ROOT, 'README.md')).toString('base64');
  ghJson(`repos/${OWNER}/${REPO}/contents/README.md`, 'PUT', {
    message: 'Initial commit: APEX MOTO README',
    content: readmeB64,
    branch,
  });
  refRes = tryGhJson(`repos/${OWNER}/${REPO}/git/refs/heads/${branch}`);
  if (!refRes.ok) throw new Error(`Failed to read branch ref after seed: ${refRes.msg}`);
}

const headSha = refRes.data.object.sha;
const headCommit = ghJson(`repos/${OWNER}/${REPO}/git/commits/${headSha}`);
const baseTreeSha = headCommit.tree.sha;
console.log(`HEAD=${headSha.slice(0, 7)} baseTree=${baseTreeSha.slice(0, 7)}`);

// 3. Create blobs & tree & commit via Git Data API
const treeItems = [];
for (const rel of DEPLOY_FILES) {
  const abs = path.join(ROOT, rel);
  if (!fs.existsSync(abs)) {
    throw new Error(`Missing deploy file: ${abs}`);
  }
  const contentB64 = fs.readFileSync(abs).toString('base64');
  console.log(`Uploading blob: ${rel} (${Math.round(fs.statSync(abs).size / 1024)} KB)`);
  const blob = ghJson(`repos/${OWNER}/${REPO}/git/blobs`, 'POST', {
    content: contentB64,
    encoding: 'base64',
  });
  treeItems.push({
    path: rel.replace(/\\/g, '/'),
    mode: '100644',
    type: 'blob',
    sha: blob.sha,
  });
}

const newTree = ghJson(`repos/${OWNER}/${REPO}/git/trees`, 'POST', {
  base_tree: baseTreeSha,
  tree: treeItems,
});
const newCommit = ghJson(`repos/${OWNER}/${REPO}/git/commits`, 'POST', {
  message: 'Deploy APEX MOTO v2: High-realism Blender models, weather/night/rain, ghost bike, slipstream, dyno & photo mode',
  tree: newTree.sha,
  parents: [headSha],
});
ghJson(`repos/${OWNER}/${REPO}/git/refs/heads/${branch}`, 'PATCH', {
  sha: newCommit.sha,
  force: false,
});
console.log(`Committed ${newCommit.sha.slice(0, 7)} to ${branch}`);

// 4. Enable GitHub Pages (ignore 409 already enabled)
try {
  ghJson(`repos/${OWNER}/${REPO}/pages`, 'POST', {
    source: { branch, path: '/' },
  });
  console.log('GitHub Pages enabled.');
} catch (err) {
  const msg = String(err.stderr || err.stdout || err.message || '');
  if (msg.includes('409') || msg.toLowerCase().includes('already')) {
    console.log('GitHub Pages already enabled.');
  } else {
    throw err;
  }
}

// 5. Poll latest build up to ~3 min
const deadline = Date.now() + 180000;
let finalStatus = 'unknown';
while (Date.now() < deadline) {
  const b = tryGhJson(`repos/${OWNER}/${REPO}/pages/builds/latest`);
  if (b.ok && b.data) {
    finalStatus = b.data.status;
    console.log(`Pages build status: ${finalStatus}`);
    if (finalStatus === 'built' || finalStatus === 'errored') break;
  } else {
    console.log('Waiting for Pages build to start...');
  }
  Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 6000);
}

const url = `https://${OWNER.toLowerCase()}.github.io/${REPO}/`;
console.log(`DEPLOY_DONE status=${finalStatus} url=${url}`);
if (finalStatus === 'errored') process.exit(1);
