import React from 'react';

export default function MetricsBadge({ metrics }) {
  if (!metrics) return null;

  const psnr = metrics.psnr != null ? Number(metrics.psnr) : null;
  const ssim = metrics.ssim != null ? Number(metrics.ssim) : null;
  const latency = metrics.latency_seconds != null ? Number(metrics.latency_seconds) : null;

  const psnrGrade = (v) => {
    if (v == null || isNaN(v)) return { color: 'text-cream-faint', tag: '—' };
    if (v > 34) return { color: 'text-fixer', tag: 'Excellent' };
    if (v > 30) return { color: 'text-amber-light', tag: 'Good' };
    return { color: 'text-spill', tag: 'Visible' };
  };

  const ssimGrade = (v) => {
    if (v == null || isNaN(v)) return { color: 'text-cream-faint', tag: '—' };
    if (v > 0.95) return { color: 'text-fixer', tag: 'Imperceptible' };
    if (v > 0.90) return { color: 'text-amber-light', tag: 'High' };
    return { color: 'text-spill', tag: 'Degraded' };
  };

  const latGrade = (v) => {
    if (v == null || isNaN(v)) return { color: 'text-cream-faint', tag: '—' };
    if (v < 5) return { color: 'text-fixer', tag: 'Fast' };
    if (v < 10) return { color: 'text-amber-light', tag: 'Moderate' };
    return { color: 'text-spill', tag: 'Slow' };
  };

  const pg = psnrGrade(psnr);
  const sg = ssimGrade(ssim);
  const lg = latGrade(latency);

  const cards = [
    {
      label: 'PSNR',
      value: psnr != null && !isNaN(psnr) ? `${psnr.toFixed(2)}` : '—',
      unit: 'dB',
      grade: pg,
    },
    {
      label: 'SSIM',
      value: ssim != null && !isNaN(ssim) ? ssim.toFixed(4) : '—',
      unit: '',
      grade: sg,
    },
    {
      label: 'Latency',
      value: latency != null && !isNaN(latency) ? `${latency.toFixed(2)}` : '—',
      unit: 's',
      grade: lg,
    },
  ];

  return (
    <div className="w-full">
      <h3 className="text-xs font-medium text-cream-dim uppercase tracking-wider mb-4">
        Protection metrics
      </h3>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
        {cards.map(({ label, value, unit, grade }, i) => (
          <div
            key={label}
            className="surface-shelf rounded-lg p-4 flex flex-col justify-between animate-fade-in"
            style={{ animationDelay: `${i * 80}ms` }}
          >
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs font-medium text-cream-dim">{label}</span>
              <span className={`text-[10px] font-mono font-medium ${grade.color}`}>{grade.tag}</span>
            </div>

            <div className={`text-2xl font-bold font-mono tabular-nums tracking-tight ${grade.color}`}>
              {value}
              {unit && <span className="text-xs text-cream-faint font-normal ml-1">{unit}</span>}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
