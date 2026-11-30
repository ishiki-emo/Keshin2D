// pixel-art-lab の「汎用整理」と同じ手順で、ドット絵の色の組を作る（palette.py から呼ぶ）。
// pixel-art-lab の core.js（quantize: 重み付きの中央値分割 → Lab 色空間で k-means）と、
// general-core.js（reference・paletteInputs: 細部・ふち・小さな目立つ色に重みを付け、種の色を選ぶ）を、そのまま使う。
// 使い方: node palette_lab.cjs <pixel-art-lab のフォルダ> <mean.bin> <raw.bin> <幅> <高さ> <色の数,色の数,…>
//   mean.bin: 幅×高さ の RGBA（マス目ごとの平均の色）。raw.bin: 4 倍の大きさの RGBA（細部を見る用）
// 出力: {"8": ["#rrggbb", …], "16": […]} を 1 行の JSON で
'use strict';
const fs = require('fs'), path = require('path');
const [lab, meanF, rawF, W, H, NS] = process.argv.slice(2);
if (!NS) { console.error('使い方: node palette_lab.cjs <pixel-art-lab のフォルダ> <mean.bin> <raw.bin> <幅> <高さ> <色の数,…>'); process.exit(2); }
const P = require(path.resolve(lab, 'core.js')), G = require(path.resolve(lab, 'general-core.js'));
const w = +W, h = +H;
const mean = new Uint8ClampedArray(fs.readFileSync(meanF)), raw = new Uint8ClampedArray(fs.readFileSync(rawF));
if (mean.length !== w * h * 4 || raw.length !== w * h * 64) { console.error('画像の大きさが合わない'); process.exit(2); }
const ref = G.reference(raw, w * 4, h * 4, w, h, mean);
const out = {};
for (const n of NS.split(',').map(Number)) {
  const gp = G.paletteInputs(ref, n, new Uint8Array(w * h));
  const weights = Uint8Array.from(gp.weights, (v) => Math.min(20, v));   // 人物の点（顔の位置）は使わない（pixel-art-lab の app.js で、人物の重みが 1 のとき）
  const q = P.quantize(mean, w, h, n, weights, gp.seeds);
  out[n] = q.palette.map((c) => '#' + c.map((v) => v.toString(16).padStart(2, '0')).join(''));
}
console.log(JSON.stringify(out));
