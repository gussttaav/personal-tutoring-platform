/*
 * BLOG-29 — `quantizer`, the interactive figure of «cuantizacion-de-llm».
 *
 * One row of 64 weights before and after quantizing: each column is a weight, the hollow
 * circle its original value, the dot what is left after rounding to the group's levels (drawn
 * as horizontal lines while there are few enough to see), and the segment between them the
 * error. The reader picks the bits, the scheme (symmetric or with a zero point) and the group
 * size, plants an outlier and rotates the row before quantizing. Three readouts: the mean
 * error against a typical weight, the bits each weight really costs with its group's metadata,
 * and how many of the levels the weights actually use.
 *
 * Every number comes from `./model.ts`. The chart draws in real pixels (it measures its box),
 * like `latency-budget`, so its labels stay legible on a phone; the controls reuse that
 * figure's classes (`lb-chip`, `lb-control`, `lb-readout`, `lb-toggle` in post.css).
 */

"use client";

import { useLocale, useTranslations } from "next-intl";
import { useEffect, useMemo, useRef, useState, useId, type RefObject } from "react";

import {
  BIT_OPTIONS,
  DEFAULT_INPUT,
  GROUP_OPTIONS,
  OUTLIER_INDEX,
  quantize,
  type Bits,
  type GroupSize,
  type QuantInput,
  type Scheme,
} from "./model";

const DEFAULT_W = 640;
const H = 280;
const TOP = 14;
const BOTTOM = 22;
const LEFT = 38;
const RIGHT = 10;
const FONT = 11;
/** Above this many levels per group the lines would merge into a solid band. */
const MAX_DRAWN_LEVELS = 16;

const PRESETS: Record<"easy" | "outlier" | "smallGroups" | "rotated", Partial<QuantInput>> = {
  easy: {},
  outlier: { outlier: true },
  smallGroups: { outlier: true, group: 16 },
  rotated: { outlier: true, rotate: true },
};

function useWidth(): [RefObject<HTMLDivElement | null>, number] {
  const ref = useRef<HTMLDivElement | null>(null);
  const [width, setWidth] = useState(DEFAULT_W);
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const measure = () => setWidth(Math.max(200, Math.round(el.clientWidth)));
    measure();
    const ro = new ResizeObserver(measure);
    ro.observe(el);
    return () => ro.disconnect();
  }, []);
  return [ref, width];
}

export default function Quantizer() {
  const t = useTranslations("blog.figures.quantizer");
  const locale = useLocale();
  const [input, setInput] = useState<QuantInput>(DEFAULT_INPUT);
  const result = useMemo(() => quantize(input), [input]);
  const set = (patch: Partial<QuantInput>) => setInput((prev) => ({ ...prev, ...patch }));

  const pctFmt = useMemo(() => new Intl.NumberFormat(locale, { maximumFractionDigits: 1, minimumFractionDigits: 1 }), [locale]);
  const numFmt = useMemo(() => new Intl.NumberFormat(locale, { maximumFractionDigits: 2 }), [locale]);
  const error = t("percent", { value: pctFmt.format(result.relError * 100) });
  const used = numFmt.format(Math.round(result.levelsUsed * 10) / 10);
  const available = numFmt.format(result.levelsAvailable);

  return (
    <div className="lb qz">
      <div className="lb-presets" role="group" aria-label={t("presets.label")}>
        {(Object.keys(PRESETS) as (keyof typeof PRESETS)[]).map((key) => (
          <button
            key={key}
            type="button"
            className="lb-chip"
            onClick={() => setInput({ ...DEFAULT_INPUT, ...PRESETS[key] })}
          >
            {t(`presets.${key}`)}
          </button>
        ))}
      </div>

      <div className="lb-readout" aria-live="polite">
        <div className="lb-readout__item lb-readout__item--answer">
          <span className="lb-readout__label">{t("readout.error")}</span>
          <span className="lb-readout__value">{error}</span>
        </div>
        <div className="lb-readout__item">
          <span className="lb-readout__label">{t("readout.bits")}</span>
          <span className="lb-readout__value">{numFmt.format(result.bitsPerWeight)}</span>
        </div>
        <div className="lb-readout__item">
          <span className="lb-readout__label">{t("readout.levels")}</span>
          <span className="lb-readout__value">{t("readout.levelsValue", { used, available })}</span>
        </div>
      </div>

      <Chart
        input={input}
        result={result}
        ariaLabel={t("aria", { error, used, available })}
        outlierLabel={t("outlierLabel")}
      />
      <p className="lb-axis-note">{input.rotate ? t("axisRotated") : t("axis")}</p>

      <div className="lb-controls">
        <Choice<string>
          label={t("bits.label")}
          value={String(input.bits)}
          options={BIT_OPTIONS.map((b) => ({ value: String(b), label: t("bits.value", { bits: b }) }))}
          onChange={(v) => set({ bits: Number(v) as Bits })}
        />
        <Choice<Scheme>
          label={t("scheme.label")}
          value={input.scheme}
          note={t("scheme.note")}
          options={(["symmetric", "asymmetric"] as const).map((s) => ({ value: s, label: t(`scheme.${s}`) }))}
          onChange={(scheme) => set({ scheme })}
        />
        <Choice<string>
          label={t("group.label")}
          value={String(input.group)}
          note={t("group.note")}
          options={GROUP_OPTIONS.map((g) => ({
            value: String(g),
            label: g === 64 ? t("group.row") : t("group.value", { size: g }),
          }))}
          onChange={(v) => set({ group: Number(v) as GroupSize })}
        />
        <div className="lb-toggles">
          <Toggle label={t("outlier.label")} note={t("outlier.note")} checked={input.outlier} onChange={(outlier) => set({ outlier })} />
          <Toggle label={t("rotate.label")} note={t("rotate.note")} checked={input.rotate} onChange={(rotate) => set({ rotate })} />
        </div>
      </div>
    </div>
  );
}

// ── The chart ────────────────────────────────────────────────────────────────────────────

function Chart({
  input,
  result,
  ariaLabel,
  outlierLabel,
}: {
  input: QuantInput;
  result: ReturnType<typeof quantize>;
  ariaLabel: string;
  outlierLabel: string;
}) {
  const [box, W] = useWidth();
  const n = result.source.length;
  const plotW = W - LEFT - RIGHT;
  const step = plotW / n;
  const x = (i: number) => LEFT + (i + 0.5) * step;
  const yMax = niceMax(Math.max(...result.source.map(Math.abs)) * 1.08);
  const y = (v: number) => TOP + ((yMax - v) / (2 * yMax)) * (H - TOP - BOTTOM);
  const ticks = [-yMax, -yMax / 2, 0, yMax / 2, yMax];
  const drawLevels = result.levelsAvailable <= MAX_DRAWN_LEVELS;
  const r = Math.max(1.6, Math.min(3.2, step * 0.32));
  const showOutlier = input.outlier && !input.rotate;

  return (
    <div ref={box} className="lb-timeline">
      <svg viewBox={`0 0 ${W} ${H}`} width={W} height={H} role="img" aria-label={ariaLabel}>
        {result.groups.map((g, gi) => (
          <rect
            key={`band-${g.start}`}
            x={LEFT + g.start * step}
            y={TOP}
            width={(g.end - g.start) * step}
            height={H - TOP - BOTTOM}
            className={gi % 2 === 0 ? "qz-band" : "qz-band qz-band--alt"}
          />
        ))}

        {ticks.map((v) => (
          <g key={v}>
            <line x1={LEFT} x2={W - RIGHT} y1={y(v)} y2={y(v)} className={v === 0 ? "lb-zero" : "lb-grid"} />
            <text x={LEFT - 6} y={y(v) + 4} textAnchor="end" className="lb-tick" fontSize={FONT}>
              {formatTick(v)}
            </text>
          </g>
        ))}

        {drawLevels &&
          result.groups.map((g) =>
            g.levels
              .filter((v) => Math.abs(v) <= yMax)
              .map((v, li) => (
                <line
                  key={`lvl-${g.start}-${li}`}
                  x1={LEFT + g.start * step + 1}
                  x2={LEFT + g.end * step - 1}
                  y1={y(v)}
                  y2={y(v)}
                  className="qz-level"
                />
              )),
          )}

        {result.source.map((v, i) => {
          const q = result.restored[i];
          return (
            <g key={i}>
              {Math.abs(y(v) - y(q)) > 0.5 && <line x1={x(i)} x2={x(i)} y1={y(v)} y2={y(q)} className="qz-err" />}
              <circle cx={x(i)} cy={y(v)} r={r} className="qz-orig" />
              <circle cx={x(i)} cy={y(q)} r={r * 0.7} className="qz-quant" />
            </g>
          );
        })}

        {showOutlier && (
          <text
            x={x(OUTLIER_INDEX) + r + 5}
            y={y(result.source[OUTLIER_INDEX]) + 4}
            className="lb-ref-label"
            fontSize={FONT}
          >
            {outlierLabel}
          </text>
        )}
      </svg>
    </div>
  );
}

/** A round axis top: 1, 2, 2.5, 3, 4, 5… times a power of ten. */
function niceMax(v: number): number {
  const p = 10 ** Math.floor(Math.log10(v));
  const m = v / p;
  const nice = [1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10].find((c) => c >= m) ?? 10;
  return nice * p;
}

function formatTick(v: number): string {
  if (v === 0) return "0";
  const s = Math.abs(v) >= 10 ? String(Math.round(v)) : String(Math.round(v * 100) / 100);
  return s.replace("-", "−");
}

// ── Controls ─────────────────────────────────────────────────────────────────────────────

function Choice<V extends string>({
  label,
  value,
  options,
  onChange,
  note,
}: {
  label: string;
  value: V;
  options: { value: V; label: string }[];
  onChange: (v: V) => void;
  note?: string;
}) {
  const id = useId();
  return (
    <div className="lb-control">
      <span id={id} className="lb-control__label">
        {label}
      </span>
      <div className="lb-segmented" role="group" aria-labelledby={id}>
        {options.map((o) => (
          <button
            key={o.value}
            type="button"
            className="lb-chip"
            aria-pressed={o.value === value}
            onClick={() => onChange(o.value)}
          >
            {o.label}
          </button>
        ))}
      </div>
      {note && <span className="lb-control__note">{note}</span>}
    </div>
  );
}

function Toggle({
  label,
  note,
  checked,
  onChange,
}: {
  label: string;
  note?: string;
  checked: boolean;
  onChange: (v: boolean) => void;
}) {
  return (
    <label className="lb-toggle">
      <input type="checkbox" checked={checked} onChange={(e) => onChange(e.target.checked)} />
      <span>
        {label}
        {note && <span className="lb-control__note">{note}</span>}
      </span>
    </label>
  );
}
