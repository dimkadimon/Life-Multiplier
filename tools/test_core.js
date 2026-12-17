// Run the page's simulation core (the <script id="core"> block) outside a browser.
const fs = require("fs");
const html = fs.readFileSync(process.argv[2], "utf8");
const m = html.match(/<script id="core">([\s\S]*?)<\/script>/);
new Function(m[1]).call(globalThis);
const { AdderSim, MulRunner } = globalThis;

function settle(sim, limit) {
  let quiet = 0;
  while (sim.gen < limit) {
    sim.step();
    if (sim.settled()) { if (++quiet >= 40) return true; } else quiet = 0;
  }
  return false;
}

// Drive a multiplication exactly like the page: waves sent whenever the register is at rest.
function runMul(sim, a, b, limit) {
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

// 1) adder regression: every sum up to 5 bits
for (const bits of [1, 2, 3, 4, 5]) {
  const sim = new AdderSim(bits);
  for (let a = 0; a < 2 ** bits; a++) for (let b = 0; b < 2 ** bits; b++) {
    sim.reset(a, b);
    const ok = settle(sim, 400 + 250 * bits) && sim.total() === a + b;
    if (!ok) { fails++; if (fails < 6) console.log("FAIL add", bits, a, b, sim.total()); }
  }
  console.log(`add ${bits} bits: all ${4 ** bits} sums checked, failures so far ${fails}`);
}

// 2) multiplier: every product up to 5 x 5
for (const n of [2, 3, 4, 5]) {
  const sim = new AdderSim(2 * n);
  for (let a = 0; a < 2 ** n; a++) for (let b = 0; b < 2 ** n; b++) {
    sim.reset(0, 0);
    const r = runMul(sim, a, b, 600 + 700 * n);
    const ok = r && r.expect === a * b && sim.total() === a * b && sim.carries === 0;
    if (!ok) { fails++; if (fails < 6) console.log("FAIL mul", n, a, b, sim && sim.total()); }
  }
  console.log(`mul ${n}x${n}: all ${4 ** n} products checked, failures so far ${fails}`);
}

// 3) multiplier: random 7- and 8-bit products
{
  let seed = 987654321; const rnd = (n) => (seed = (seed * 1103515245 + 12345) >>> 0) % n;
  for (const n of [7, 8]) {
    const sim = new AdderSim(2 * n);
    for (let t = 0; t < 30; t++) {
      const a = rnd(2 ** n), b = rnd(2 ** n);
      sim.reset(0, 0);
      const r = runMul(sim, a, b, 400 + 800 * n);
      const ok = r && sim.total() === a * b && sim.carries === 0;
      if (!ok) { fails++; if (fails < 6) console.log("FAIL mul", n, a, b, sim && sim.total()); }
    }
    console.log(`mul ${n}x${n}: 30 random products checked, failures so far ${fails}`);
  }
}

// 4) wave count = number of 1-bits in b
{
  const sim = new AdderSim(8);
  sim.reset(0, 0);
  const r = runMul(sim, 5, 13, 5000);
  const want = (13).toString(2).split("").filter((c) => c === "1").length;
  if (!r || r.roundTotal !== want || sim.total() !== 65) { fails++; console.log("FAIL waves", r && r.roundTotal, sim.total()); }
  else console.log(`waves for 5 x 13: ${r.roundTotal} (one per 1-bit of 13), result ${sim.total()}`);
}

// 5) labels read back from the blocks
{
  const sim = new AdderSim(4);
  sim.reset(0, 0);
  runMul(sim, 3, 3, 5000);
  const txt = sim.marks().map((x) => x.text).join("");
  if (txt !== "1001" || sim.total() !== 9) { fails++; console.log("FAIL marks", txt, sim.total()); }
  else console.log("marks for 3 x 3 = 9 (low bit first):", txt);
}

// 6) RLE round trip on the multiplier's start position
{
  const sim = new AdderSim(6);
  sim.reset(0, 0);
  new MulRunner(sim, 6, 7).tick();
  const rle = sim.rle();
  console.log(rle.split("\n")[0], "| population", sim.population());
  fs.writeFileSync(process.argv[3] || "/dev/null", rle);
}

process.exit(fails ? 1 : 0);
