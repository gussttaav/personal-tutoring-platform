/*
 * BLOG-29 — the quantizer model behind «cuantizacion-de-llm»'s interactive figure. The post's
 * prose quotes the errors of the presets, so they are pinned here.
 */

import {
  BASE_WEIGHTS,
  DEFAULT_INPUT,
  OUTLIER_INDEX,
  OUTLIER_VALUE,
  hadamard,
  quantize,
  quantizeGroup,
  weights,
  type QuantInput,
} from "../quantizer/model";

const run = (over: Partial<QuantInput> = {}) => quantize({ ...DEFAULT_INPUT, ...over });
const pct = (x: number) => Math.round(x * 1000) / 10;

describe("quantizeGroup", () => {
  it("reproduces the post's worked example (symmetric, 4 bits)", () => {
    const g = quantizeGroup([0.12, -0.48, 0.33, 0.05, -0.21, 0.91, -0.07, 0.4], 4, "symmetric");
    expect(g.scale).toBeCloseTo(0.13, 10);
    expect(g.restored.map((x) => Math.round(x / 0.13))).toEqual([1, -4, 3, 0, -2, 7, -1, 3]);
    expect(g.levels).toHaveLength(15);
  });

  it("never errs by more than half a step inside the range", () => {
    const g = quantizeGroup(BASE_WEIGHTS, 4, "symmetric");
    BASE_WEIGHTS.forEach((x, i) => expect(Math.abs(x - g.restored[i])).toBeLessThanOrEqual(g.scale / 2 + 1e-12));
  });

  it("uses the ternary set at 2 bits symmetric", () => {
    const g = quantizeGroup(BASE_WEIGHTS, 2, "symmetric");
    expect(new Set(g.restored.map((x) => Math.round(x / g.scale)))).toEqual(new Set([-1, 0, 1]));
  });

  it("gives the asymmetric scheme one more level and a zero point", () => {
    const g = quantizeGroup([0, 1, 2, 3], 2, "asymmetric");
    expect(g.levels).toEqual([0, 1, 2, 3]);
    expect(g.restored).toEqual([0, 1, 2, 3]);
  });
});

describe("hadamard", () => {
  it("preserves the length of the row and is its own inverse", () => {
    const w = weights(true);
    const r = hadamard(w);
    const norm = (v: number[]) => Math.hypot(...v);
    expect(norm(r)).toBeCloseTo(norm(w), 10);
    hadamard(r).forEach((x, i) => expect(x).toBeCloseTo(w[i], 10));
  });

  it("spreads the outlier over every coordinate", () => {
    const r = hadamard(weights(true));
    expect(Math.max(...r.map(Math.abs))).toBeLessThan(OUTLIER_VALUE / 2);
  });

  it("refuses a length that is not a power of two", () => {
    expect(() => hadamard([1, 2, 3])).toThrow();
  });
});

describe("quantize: the figures the post quotes", () => {
  it("plants the outlier only when asked", () => {
    expect(weights(false)[OUTLIER_INDEX]).toBe(BASE_WEIGHTS[OUTLIER_INDEX]);
    expect(weights(true)[OUTLIER_INDEX]).toBe(OUTLIER_VALUE);
  });

  it("4 bits, one scale for the row: 10.1 % of a typical weight, 13 of 15 levels", () => {
    const r = run();
    expect(pct(r.relError)).toBe(10.1);
    expect(r.levelsUsed).toBe(13);
    expect(r.levelsAvailable).toBe(15);
    expect(r.bitsPerWeight).toBe(4.25);
  });

  it("falls with more bits and grows with fewer", () => {
    expect(pct(run({ bits: 8 }).relError)).toBe(0.5);
    expect(pct(run({ bits: 3 }).relError)).toBe(25.4);
    expect(pct(run({ bits: 2 }).relError)).toBe(73.1);
  });

  it("one outlier: 52.9 %, only 5 of 15 levels used", () => {
    const r = run({ outlier: true });
    expect(pct(r.relError)).toBe(52.9);
    expect(r.levelsUsed).toBe(5);
  });

  it("smaller groups contain the outlier at the price of metadata", () => {
    const r = run({ outlier: true, group: 16 });
    expect(pct(r.relError)).toBe(29.9);
    expect(r.bitsPerWeight).toBe(5);
    expect(run({ group: 32 }).bitsPerWeight).toBe(4.5);
    expect(run({ group: 32, scheme: "asymmetric" }).bitsPerWeight).toBe(5);
  });

  it("the rotation brings the outlier case back near the easy one at the same bits", () => {
    const r = run({ outlier: true, rotate: true });
    expect(pct(r.relError)).toBe(13.5);
    expect(r.levelsUsed).toBe(14);
    expect(r.bitsPerWeight).toBe(4.25);
  });

  it("restores the rotated row, not the original, when rotating", () => {
    const r = run({ outlier: true, rotate: true });
    expect(r.source).toEqual(hadamard(weights(true)));
    expect(r.restored).toHaveLength(64);
  });
});
