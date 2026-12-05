export function Card({ title, subtitle, children, className = "", action }) {
  return (
    <section className={`rounded-2xl border border-line bg-white p-5 shadow-[0_1px_2px_rgba(12,45,87,0.04)] ${className}`}>
      {(title || action) && (
        <div className="flex flex-wrap items-start justify-between gap-2">
          <div>
            {title && <h3 className="text-[15px] font-semibold text-ink">{title}</h3>}
            {subtitle && <p className="mt-0.5 text-[13px] text-ink-2">{subtitle}</p>}
          </div>
          {action}
        </div>
      )}
      <div className={title ? "mt-4" : ""}>{children}</div>
    </section>
  );
}

/** Deretan KPI dalam satu panel, dipisah garis tipis. */
export function StatStrip({ items }) {
  return (
    <div className="grid grid-cols-2 gap-px overflow-hidden rounded-2xl border border-line bg-line sm:grid-cols-3 lg:grid-cols-5">
      {items.map((s) => (
        <div key={s.label} className="bg-white p-4 sm:p-5">
          <p className="text-[13px] text-ink-2">{s.label}</p>
          <p className={`tabular mt-1 text-[26px] font-bold leading-tight tracking-tight ${s.emphasis ? "text-brand" : "text-navy"}`}>
            {s.value}
          </p>
          {s.hint && <p className="mt-1 text-xs text-ink-2">{s.hint}</p>}
        </div>
      ))}
      {items.length % 2 === 1 && <div className="bg-white sm:hidden" />}
    </div>
  );
}

export function Loading({ text = "Memuat data..." }) {
  return (
    <div role="status" className="flex items-center gap-3 rounded-2xl border border-line bg-white p-6 text-sm text-ink-2">
      <span className="h-4 w-4 animate-spin rounded-full border-2 border-brand border-t-transparent" />
      {text}
    </div>
  );
}

export function ErrorBox({ error, hint }) {
  return (
    <div role="alert" className="rounded-2xl border border-critical/30 bg-critical/5 p-5 text-sm">
      <p className="font-semibold text-critical">Data tidak dapat dimuat</p>
      <p className="mt-1 text-ink">{error?.message ?? String(error)}</p>
      {hint && <p className="mt-2 text-ink-2">{hint}</p>}
    </div>
  );
}

export function Select({ label, value, onChange, options }) {
  return (
    <label className="flex flex-col gap-1.5 text-[13px] font-medium text-ink-2">
      {label}
      <select
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="rounded-xl border border-line bg-white px-3 py-2.5 text-sm font-normal text-ink shadow-[0_1px_2px_rgba(12,45,87,0.04)] focus:border-brand focus:outline-none"
      >
        {options.map((o) => (
          <option key={o.value} value={o.value}>
            {o.label}
          </option>
        ))}
      </select>
    </label>
  );
}

export function Badge({ children, className = "" }) {
  return <span className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold ${className}`}>{children}</span>;
}
