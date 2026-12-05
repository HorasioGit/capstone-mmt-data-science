/** Ikon pengukur tekanan (pressure gauge) — penanda bengkel kompresor. */
export default function Logo({ className = "h-10 w-10" }) {
  return (
    <svg viewBox="0 0 40 40" className={className} aria-hidden="true">
      <rect width="40" height="40" rx="11" fill="#ffffff" fillOpacity="0.12" />
      <path d="M9 26a11 11 0 1 1 22 0" fill="none" stroke="#ffffff" strokeOpacity="0.45" strokeWidth="3" strokeLinecap="round" />
      <path d="M9 26a11 11 0 0 1 6.2-9.9" fill="none" stroke="#7fb6f5" strokeWidth="3" strokeLinecap="round" />
      <path d="M20 26 L27 17.5" stroke="#ffffff" strokeWidth="2.6" strokeLinecap="round" />
      <circle cx="20" cy="26" r="2.8" fill="#ffffff" />
    </svg>
  );
}
