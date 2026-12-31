import fs from 'node:fs';
import path from 'node:path';

const dataSrc = fs.readFileSync(path.resolve('moto-racer', 'data.js'), 'utf8');
const EXPECTED_IDS = [...dataSrc.matchAll(/id:\s*'([^']+)'/g)].map((m) => m[1]);

const modelsDir = path.resolve('moto-racer', 'models');
const REQUIRED_NODES = [
  'WheelFront',
  'WheelRear',
  'Rider',
  'NumberNose',
  'NumberTailL',
  'NumberTailR',
  'ExhaustL',
  'ExhaustR',
];
const REQUIRED_MATS = [
  'Paint_Primary',
  'Paint_Secondary',
  'Rim',
  'BrakeLight',
];

let failed = false;
console.log(`Checking ${EXPECTED_IDS.length} GLBs from data.js...`);

for (const id of EXPECTED_IDS) {
  const fp = path.join(modelsDir, `${id}.glb`);
  if (!fs.existsSync(fp)) {
    console.error(`FAIL ${id}: missing file ${fp}`);
    failed = true;
    continue;
  }
  const buf = fs.readFileSync(fp);
  if (buf.length < 20) {
    console.error(`FAIL ${id}: file too small (${buf.length} bytes)`);
    failed = true;
    continue;
  }
  const magic = buf.readUInt32LE(0);
  const version = buf.readUInt32LE(4);
  const totalLen = buf.readUInt32LE(8);
  const chunkLen = buf.readUInt32LE(12);
  const chunkType = buf.readUInt32LE(16);

  if (magic !== 0x46546c67 || version !== 2 || chunkType !== 0x4e4f534a) {
    console.error(`FAIL ${id}: invalid GLB header (magic=${magic.toString(16)} ver=${version})`);
    failed = true;
    continue;
  }
  const jsonStr = buf.subarray(20, 20 + chunkLen).toString('utf8');
  const gltf = JSON.parse(jsonStr);
  const nodeNames = (gltf.nodes || []).map((n) => n.name || '');
  const matNames = (gltf.materials || []).map((m) => m.name || '');

  const missingNodes = REQUIRED_NODES.filter((n) => !nodeNames.includes(n));
  const missingMats = REQUIRED_MATS.filter((m) => !matNames.includes(m));
  const hasCube = nodeNames.includes('Cube');
  const ok = missingNodes.length === 0 && missingMats.length === 0 && !hasCube;

  console.log(
    `${ok ? 'PASS' : 'FAIL'} ${id}: ${Math.round(buf.length / 1024)} KB (hdr=${totalLen})`
  );
  if (!ok) {
    console.error(`  missingNodes=${missingNodes.join(',')} missingMats=${missingMats.join(',')} hasCube=${hasCube}`);
    failed = true;
  }
}

if (failed) process.exit(1);
console.log(`ALL ${EXPECTED_IDS.length} GLBS PASSED`);
