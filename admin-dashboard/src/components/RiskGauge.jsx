import { pct } from "../lib/format";

const MAX = 0.6; // skala pengukur 0–60%
const CX = 120, CY = 120, R = 92;

function point(v, r = R) {
  const a = Math.PI * (1 - Math.min(v, MAX) / MAX);
  return [CX + r * Math.cos(a), CY - r * Math.sin(a)];
}

function arc(from, to) {
  const [x1, y1] = point(from);
  const [x2, y2] = point(to);
  return `M ${x1} ${y1} A ${R} ${R} 0 0 1 ${x2} ${y2}`;
}

/**
 * Pengukur risiko berbentuk pressure gauge, seperti manometer di kompresor.
 * Zona: hijau di bawah batas model, kuning sampai 35%, merah di atasnya.
 */
export default function RiskGauge({ value, threshold, label }) {
  const high = Math.max(threshold, 0.35);
  const angle = 180 * (Math.min(value, MAX) / MAX) - 90; // -90 = kiri, 90 = kanan
  const ticks = [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6];

  return (
    <figure className="flex flex-col items-center">
      <svg viewBox="0 0 240 132" className="w-full max-w-[300px]" role="img" aria-label={`Peluang batal ${pct(value)}`}>
        <path d={arc(0, MAX)} stroke="#e7f0fb" strokeWidth="18" fill="none" />
        <path d={arc(0, threshold)} stroke="#0aac23" strokeWidth="18" fill="none" />
        <path d={arc(threshold, high)} stroke="#fbb315" strokeWidth="18" fill="none" />
        <path d={arc(high, MAX)} stroke="#dc3c3d" strokeWidth="18" fill="none" />
        {ticks.map((t) => {
          const [x1, y1] = point(t, R - 14);
          const [x2, y2] = point(t, R - 22);
          const [tx, ty] = point(t, R - 34);
          return (
            <g key={t}>
              <line x1={x1} y1={y1} x2={x2} y2={y2} stroke="#5a6b80" strokeWidth="1.5" />
              <text x={tx} y={ty + 4} textAnchor="middle" fontSize="10" fill="#5a6b80">
                {t * 100}
              </text>
            </g>
          );
        })}
        <g style={{ transform: `rotate(${angle}deg)`, transformOrigin: `${CX}px ${CY}px`, transition: "transform 450ms cubic-bezier(.3,1.4,.6,1)" }}>
          <line x1={CX} y1={CY} x2={CX} y2={CY - R + 50} stroke="#0c2d57" strokeWidth="4" strokeLinecap="round" />
        </g>
        <circle cx={CX} cy={CY} r="9" fill="#0c2d57" />
        <circle cx={CX} cy={CY} r="3.5" fill="#ffffff" />
      </svg>
      <figcaption className="mt-2 text-center">
        <span className="tabular block text-4xl font-bold tracking-tight text-navy">{pct(value)}</span>
        <span className="text-sm text-ink-2">{label}</span>
      </figcaption>
    </figure>
  );
}
