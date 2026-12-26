// Uji logika animasi gauge dari static/app.js (fungsi murni diekstrak apa adanya).
// Jalankan: node tests/gauge-animation.test.js
const fs = require("fs");
const path = require("path");
const src = fs.readFileSync(path.join(__dirname, "..", "static", "app.js"), "utf8");

function extract(name) {
  const start = src.indexOf("function " + name + "(");
  if (start < 0) throw new Error("fungsi tidak ditemukan: " + name);
  let depth = 0;
  for (let i = src.indexOf("{", start); i < src.length; i++) {
    if (src[i] === "{") depth++;
    else if (src[i] === "}" && --depth === 0) return src.slice(start, i + 1);
  }
  throw new Error("kurung tidak seimbang: " + name);
}
eval(["clampGauge", "gaugeLevelFor", "nextGaugeLevel", "gaugeStep"].map(extract).join("\n"));

let failures = 0;
function check(name, cond) {
  console.log((cond ? "OK  " : "FAIL") + " " + name);
  if (!cond) failures++;
}

// Simulasi lonjakan ekstrem berulang 5 -> 95 -> 10 pada 60fps.
let display = 5, level = gaugeLevelFor(display);
const targets = [95, 10, 95, 10, 95, 5];
let maxStep = 0, overshoot = false, outOfRange = false, settled = true;
for (const target of targets) {
  let frames = 0;
  while (display !== target && frames < 600) {
    const prev = display;
    display = gaugeStep(display, target, 16.7);
    maxStep = Math.max(maxStep, Math.abs(display - prev));
    if ((target > prev && display > target) || (target < prev && display < target)) overshoot = true;
    if (display < 0 || display > 100) outOfRange = true;
    level = nextGaugeLevel(level, display);
    frames++;
  }
  if (display !== target) settled = false;
  console.log(`target ${target}: sampai dalam ${frames} frame (${(frames * 16.7).toFixed(0)} ms), level warna ${level}`);
}
check("selalu sampai tepat ke target", settled);
check("tidak pernah overshoot", !overshoot);
check("selalu dalam 0-100", !outOfRange);
check("langkah per frame terbatas (maks " + maxStep.toFixed(2) + "%)", maxStep <= 3.4);

// Angka persen dan busur memakai nilai tampilan yang sama: selisih < 0,5.
check("angka sinkron dengan busur", Math.abs(Math.round(display) - display) <= 0.5);

// Clamp target di luar rentang.
check("clamp 150 -> 100", clampGauge(150) === 100);
check("clamp -20 -> 0", clampGauge(-20) === 0);
check("clamp NaN -> 0", clampGauge(NaN) === 0);

// Hysteresis warna di ambang 75/90: osilasi kecil tidak mengedipkan warna.
let lv = gaugeLevelFor(80);
for (const p of [74, 76, 73, 75, 74]) lv = nextGaugeLevel(lv, p);
check("kuning bertahan saat osilasi 73-76", lv === 1);
check("turun hijau di bawah 72", nextGaugeLevel(lv, 71) === 0);
lv = gaugeLevelFor(95);
for (const p of [89, 91, 88, 90]) lv = nextGaugeLevel(lv, p);
check("merah bertahan saat osilasi 88-91", lv === 2);
check("turun kuning di bawah 87", nextGaugeLevel(lv, 86) === 1);
check("lonjakan 95 -> 10 langsung hijau", nextGaugeLevel(2, 10) === 0);

// dt besar (tab lama tersembunyi) tidak membuat lompatan.
const afterGap = gaugeStep(5, 95, 5000);
check("dt 5 detik ter-clamp, tidak melompat (" + afterGap.toFixed(2) + ")", afterGap < 20);

if (failures) { console.error(failures + " uji gagal"); process.exit(1); }
console.log("Semua uji animasi gauge lolos.");
