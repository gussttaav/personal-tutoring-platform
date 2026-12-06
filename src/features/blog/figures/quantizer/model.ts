/*
 * BLOG-29 — the quantizer behind «cuantizacion-de-llm»'s interactive figure (pure, unit-tested).
 *
 * One row of 64 weights is quantized the way the post explains: split into groups, one scale
 * per group (plus a zero point when the scheme is asymmetric), every weight rounded to the
 * nearest level and clamped to the range. The reader can plant one outlier and rotate the row
 * with a Hadamard matrix before quantizing (QuaRot's idea). The post's prose quotes the errors
 * this returns for its presets, so a change here must change there
 * (content/blog/{es,en}/cuantizacion-de-llm.mdx, and the pinned values in the test).
 *
 * Choices, stated once:
 *   - The weights are 64 draws of a standard normal (Python `random.seed(29)`, `random.gauss`,
 *     rounded to two decimals): a stand-in for one row of a layer, whose weights are roughly
 *     bell-shaped. The unit is arbitrary; only ratios matter.
 *   - The outlier replaces weight 9 with 12, about 4.5 times the largest of the others and
 *     some 14 times their mean magnitude: the shape LLM.int8() describes (a few values one
 *     order of magnitude above the rest), not a measured value.
 *   - Symmetric quantization uses the restricted range −qmax…qmax (qmax = 2^(b−1) − 1), so it
 *     has 2^b − 1 levels and zero is exact; at 2 bits that is {−1, 0, 1}, BitNet's ternary set.
 *     Asymmetric uses 0…2^b − 1 with a rounded zero point.
 *   - Bits per weight count the metadata at 16 bits each: one FP16 scale per group, plus one
 *     FP16 zero (or minimum) when asymmetric. With groups of 32 that gives llama.cpp's Q4_0
 *     (4.5) and Q4_1 (5.0).
 *   - The rotation is the orthonormal Sylvester–Hadamard matrix of size 64 (entries ±1/8),
 *     applied to the whole row. It preserves lengths, so the error measured on the rotated
 *     row is the error on the original once rotated back.
 *   - Errors are reported against one fixed yardstick, the RMS of the weights without the
 *     outlier (`TYPICAL_WEIGHT`): «the error is 10 % of a typical weight».
 */

/** 64 standard-normal draws (seed 29), one row of a layer. */
export const BASE_WEIGHTS: readonly number[] = [
  -0.88, -0.27, 0.46, -0.68, -0.92, -0.06, -2.33, 1.37, 0.86, 0.66, 0.15, 0.92, 0.89, -0.01, -0.81, -0.65,
  -0.13, -1.08, 0.51, 0.94, -1.49, 0.97, -0.61, -0.25, -0.39, -0.75, -0.7, -0.05, -1.49, 0.93, -1.66, -0.16,
  0.06, -1.33, -0.62, -0.8, -1.28, -1.17, 1.91, 1.37, -0.37, 0.41, 0.54, 0.74, 0.91, 0.42, -1.26, 0.74,
  -2.29, 0.49, -0.47, -0.74, 1.1, -1.1, 1.59, -0.33, 0.66, -0.15, -0.47, 2.64, 2.25, 0.31, 0.46, -0.29,
];

/**
 * The yardstick for every error: the root-mean-square of the 64 weights WITHOUT the outlier.
 * A fixed denominator, so planting the outlier (which inflates the row's own RMS) cannot make
 * the error look smaller, and the rotation (which preserves the error's length) compares fairly.
 */
export const TYPICAL_WEIGHT = Math.sqrt(BASE_WEIGHTS.reduce((a, x) => a + x * x, 0) / BASE_WEIGHTS.length);

export const OUTLIER_INDEX = 9;
export const OUTLIER_VALUE = 12;

export const BIT_OPTIONS = [8, 4, 3, 2] as const;
export type Bits = (typeof BIT_OPTIONS)[number];

export const GROUP_OPTIONS = [64, 32, 16] as const;
export type GroupSize = (typeof GROUP_OPTIONS)[number];

export type Scheme = "symmetric" | "asymmetric";

/** Metadata stored per group, in bits (an FP16 number). */
export const META_BITS = 16;

export interface QuantInput {
  bits: Bits;
  scheme: Scheme;
  group: GroupSize;
  outlier: boolean;
  rotate: boolean;
}

export const DEFAULT_INPUT: QuantInput = {
  bits: 4,
  scheme: "symmetric",
  group: 64,
  outlier: false,
  rotate: false,
};

export interface QuantGroup {
  start: number;
  /** Exclusive. */
  end: number;
  scale: number;
  /** Every representable value of the group, ascending (dequantized). */
  levels: number[];
  /** How many distinct levels the group's weights actually landed on. */
  used: number;
}

export interface QuantResult {
  /** The row that gets quantized: the weights, rotated when `rotate` is on. */
  source: number[];
  /** `source` after quantizing and dequantizing. */
  restored: number[];
  groups: QuantGroup[];
  /** Root-mean-square error over the typical weight, `TYPICAL_WEIGHT` (0.05 = 5 %). */
  relError: number;
  /** The largest single error, over the typical weight. */
  maxError: number;
  bitsPerWeight: number;
  /** Levels a group can use. */
  levelsAvailable: number;
  /** Mean over groups of the levels actually used. */
  levelsUsed: number;
}

export function weights(outlier: boolean): number[] {
  const w = [...BASE_WEIGHTS];
  if (outlier) w[OUTLIER_INDEX] = OUTLIER_VALUE;
  return w;
}

/** Orthonormal fast Walsh–Hadamard transform. `v.length` must be a power of two. */
export function hadamard(v: readonly number[]): number[] {
  const n = v.length;
  if (n === 0 || (n & (n - 1)) !== 0) throw new Error(`hadamard: length ${n} is not a power of two`);
  const out = [...v];
  for (let h = 1; h < n; h *= 2) {
    for (let i = 0; i < n; i += 2 * h) {
      for (let j = i; j < i + h; j++) {
        const a = out[j];
        const b = out[j + h];
        out[j] = a + b;
        out[j + h] = a - b;
      }
    }
  }
  const norm = 1 / Math.sqrt(n);
  return out.map((x) => x * norm);
}

export function levelCount(bits: Bits, scheme: Scheme): number {
  return scheme === "symmetric" ? 2 ** bits - 1 : 2 ** bits;
}

/** Quantize one group and dequantize it back. Pure. */
export function quantizeGroup(
  values: readonly number[],
  bits: Bits,
  scheme: Scheme,
): { restored: number[]; scale: number; levels: number[]; used: number } {
  if (scheme === "symmetric") {
    const qmax = 2 ** (bits - 1) - 1;
    const absMax = Math.max(...values.map(Math.abs));
    const scale = absMax === 0 ? 1 : absMax / qmax;
    const q = values.map((x) => clamp(Math.round(x / scale), -qmax, qmax));
    const levels = Array.from({ length: 2 * qmax + 1 }, (_, i) => (i - qmax) * scale);
    return { restored: q.map((k) => k * scale), scale, levels, used: new Set(q).size };
  }
  const qmax = 2 ** bits - 1;
  const lo = Math.min(...values);
  const hi = Math.max(...values);
  const scale = hi === lo ? 1 : (hi - lo) / qmax;
  const zero = Math.round(-lo / scale);
  const q = values.map((x) => clamp(Math.round(x / scale) + zero, 0, qmax));
  const levels = Array.from({ length: qmax + 1 }, (_, i) => (i - zero) * scale);
  return { restored: q.map((k) => (k - zero) * scale), scale, levels, used: new Set(q).size };
}

export function quantize(input: QuantInput): QuantResult {
  const w = weights(input.outlier);
  const source = input.rotate ? hadamard(w) : w;
  const restored: number[] = [];
  const groups: QuantGroup[] = [];
  for (let start = 0; start < source.length; start += input.group) {
    const end = Math.min(source.length, start + input.group);
    const g = quantizeGroup(source.slice(start, end), input.bits, input.scheme);
    restored.push(...g.restored);
    groups.push({ start, end, scale: g.scale, levels: g.levels, used: g.used });
  }
  const errors = source.map((x, i) => x - restored[i]);
  const metaPerGroup = input.scheme === "symmetric" ? META_BITS : 2 * META_BITS;
  return {
    source,
    restored,
    groups,
    relError: Math.sqrt(mean(errors.map((e) => e * e))) / TYPICAL_WEIGHT,
    maxError: Math.max(...errors.map(Math.abs)) / TYPICAL_WEIGHT,
    bitsPerWeight: input.bits + metaPerGroup / input.group,
    levelsAvailable: levelCount(input.bits, input.scheme),
    levelsUsed: mean(groups.map((g) => g.used)),
  };
}

function clamp(x: number, lo: number, hi: number): number {
  return Math.min(hi, Math.max(lo, x));
}

function mean(xs: readonly number[]): number {
  return xs.reduce((a, b) => a + b, 0) / xs.length;
}
