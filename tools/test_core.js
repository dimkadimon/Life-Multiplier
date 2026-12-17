// Run the page's simulation core (the <script id="core"> block) outside a browser.
const fs = require("fs");
const html = fs.readFileSync(process.argv[2], "utf8");
const m = html.match(/<script id="core">([\s\S]*?)<\/script>/);
new Function(m[1]).call(globalThis);
const { AdderSim, MulRunner, volley, maxLoad } = globalThis;

function settle(sim, limit) {
  let quiet = 0;
  while (sim.gen < limit) {
    sim.step();
    if (sim.settled()) { if (++quiet >= 40) return true; } else quiet = 0;
  }
  return false;
}

// Drive a multiplication exactly like the page: volley when possible, waves otherwise.
function runMul(sim, a, b, limit) {
  if (volley(sim, a, b)) return "volley";
  sim.reset(0, 0);
  const r = new MulRunner(sim, a, b);
  let g = 0;
  while (g < limit) {
    const st = r.tick();
    if (st === "done") return r;
    sim.step();
    g++;
  }
  return null;
}

let fails = 0;

// 1) adder regression: every sum up to 5 bits (pitch 10)
for (const bits of [1, 2, 3, 4, 5]) {
  const sim = new AdderSim(bits);
  for (let a = 0; a < 2 ** bits; a++) for (let b = 0; b < 2 ** bits; b++) {
    sim.reset(a, b);
    const ok = settle(sim, 400 + 250 * bits) && sim.total() === a + b;
    if (!ok) { fails++; if (fails < 6) console.log("FAIL add", bits, a, b, sim.total()); }
  }
  console.log(`add ${bits} bits: all ${4 ** bits} sums checked, failures so far ${fails}`);
}

// 2) multiplier: every product up to 5 x 5, volley when in class else waves
let nVolley = 0, nWaves = 0;
for (const n of [2, 3, 4, 5]) {
  const sim = new AdderSim(2 * n, 16);
  for (let a = 0; a < 2 ** n; a++) for (let b = 0; b < 2 ** n; b++) {
    const mode = runMul(sim, a, b, 600 + 700 * n);
    if (mode === "volley") nVolley++; else if (mode) nWaves++;
    const ok = mode && settle(sim, 600 + 700 * n) && sim.total() === a * b && sim.carries === 0;
    if (!ok) { fails++; if (fails < 6) console.log("FAIL mul", n, a, b, sim && sim.total(), mode); }
  }
  console.log(`mul ${n}x${n}: all ${4 ** n} products checked, failures so far ${fails}`);
}

// 3) multiplier: random 7- and 8-bit products
{
  let seed = 987654321; const rnd = (n) => (seed = (seed * 1103515245 + 12345) >>> 0) % n;
  for (const n of [7, 8]) {
    const sim = new AdderSim(2 * n, 16);
    for (let t = 0; t < 30; t++) {
      const a = rnd(2 ** n), b = rnd(2 ** n);
      const mode = runMul(sim, a, b, 400 + 800 * n);
      const ok = mode && settle(sim, 400 + 800 * n) && sim.total() === a * b;
      if (!ok) { fails++; if (fails < 6) console.log("FAIL mul", n, a, b, sim && sim.total(), mode); }
    }
    console.log(`mul ${n}x${n}: 30 random products checked, failures so far ${fails}`);
  }
}

// 4) wave fallback: 15 x 15 needs waves (a digit takes 4 partial products)
{
  const sim = new AdderSim(8, 16);
  const r = runMul(sim, 15, 15, 8000);
  const want = (15).toString(2).split("").filter((c) => c === "1").length;
  const ok = r && r.roundTotal === want && settle(sim, 8000) && sim.total() === 225;
  if (!ok) { fails++; console.log("FAIL waves", r && r.roundTotal, sim.total()); }
  else console.log(`waves for 15 x 15: ${r.roundTotal} waves (fallback), result ${sim.total()}`);
  console.log(`class note: 15x15 maxLoad=${maxLoad(15, 15)}, 3x3 maxLoad=${maxLoad(3, 3)}`);
}

// 5) labels read back from the blocks
{
  const sim = new AdderSim(6, 16);
  volley(sim, 3, 3);
  const oksettle = settle(sim, 5000);
  const txt = sim.marks().map((x) => x.text).join("");
  if (txt !== "100100" || sim.total() !== 9 || !oksettle) { fails++; console.log("FAIL marks", txt, sim.total()); }
  else console.log("marks for 3 x 3 = 9 on a 6-bit row (low bit first):", txt);
}

// 6) RLE round trip on the volley start position
{
  const sim = new AdderSim(6, 16);
  volley(sim, 6, 7);
  const rle = sim.rle();
  console.log(rle.split("\n")[0], "| population", sim.population());
  fs.writeFileSync(process.argv[3] || "/dev/null", rle);
}

console.log(`multiply modes: ${nVolley} single-volley, ${nWaves} wave-fallback`);
process.exit(fails ? 1 : 0);
