import React from 'react';

export default function Controls({
  epsilon = 16,
  onEpsilonChange,
  mode = 'gray',
  onModeChange,
  onProtect,
  loading = false,
  disabled = false,
}) {
  const inactive = disabled && !loading;

  const getTier = (val) => {
    if (val <= 10) return { label: 'Subtle', color: 'text-fixer', desc: 'Near-invisible. Protects against baseline extractors.' };
    if (val <= 20) return { label: 'Balanced', color: 'text-amber-light', desc: 'Optimal disruption against Stable Diffusion and LoRA.' };
    return { label: 'Maximum', color: 'text-spill', desc: 'Aggressive perturbation for maximum anti-scraping.' };
  };

  const tier = getTier(epsilon);

  return (
    <div className={`surface-tray rounded-xl p-5 md:p-6 flex flex-col gap-6 transition-opacity ${inactive ? 'opacity-40 pointer-events-none' : ''}`}>

      {/* ── Epsilon slider ── */}
      <div className="flex flex-col gap-3">
        <div className="flex items-center justify-between">
          <label className="text-xs font-medium text-cream-dim uppercase tracking-wider">
            Strength
          </label>
          <div className="flex items-center gap-2">
            <span className={`text-xs font-medium ${inactive ? 'text-cream-faint' : tier.color}`}>{tier.label}</span>
            <span className="font-mono text-base font-bold text-cream tabular-nums">
              {epsilon}<span className="text-cream-faint font-normal text-xs ml-0.5">/255</span>
            </span>
          </div>
        </div>

        <input
          type="range"
          min="4"
          max="32"
          step="1"
          value={epsilon}
          disabled={loading || disabled}
          onChange={(e) => onEpsilonChange(Number(e.target.value))}
          className="w-full darkroom-slider"
        />

        {/* Presets */}
        <div className="grid grid-cols-3 gap-2">
          {[
            { val: 8, name: 'Subtle' },
            { val: 16, name: 'Balanced' },
            { val: 24, name: 'Maximum' },
          ].map(({ val, name }) => (
            <button
              key={val}
              type="button"
              disabled={loading || disabled}
              onClick={() => onEpsilonChange(val)}
              className={`py-2 px-2 rounded-md text-xs font-medium text-center transition-all border ${
                inactive
                  ? 'bg-darkroom-edge text-cream-faint border-darkroom-shelf cursor-not-allowed'
                  : epsilon === val
                    ? 'bg-amber/15 text-amber border-amber/40 cursor-pointer'
                    : 'bg-darkroom-edge text-cream-faint border-darkroom-shelf hover:bg-darkroom-shelf hover:text-cream-dim cursor-pointer'
              }`}
            >
              <div>{name}</div>
              <div className="font-mono text-[10px] mt-0.5 opacity-70">ε={val}</div>
            </button>
          ))}
        </div>

        <p className="text-[11px] text-cream-faint leading-relaxed">{tier.desc}</p>
      </div>

      {/* ── Strategy toggle ── */}
      <div className="flex flex-col gap-2.5">
        <label className="text-xs font-medium text-cream-dim uppercase tracking-wider">
          Strategy
        </label>

        <div className="grid grid-cols-2 gap-2">
          <button
            type="button"
            disabled={loading || disabled}
            onClick={() => onModeChange('gray')}
            className={`py-2.5 px-3 rounded-md text-xs font-medium transition-all border flex flex-col items-center gap-1 ${
              inactive
                ? 'bg-darkroom-edge text-cream-faint border-darkroom-shelf cursor-not-allowed'
                : mode === 'gray'
                  ? 'bg-amber/12 text-amber border-amber/40 cursor-pointer'
                  : 'bg-darkroom-edge text-cream-faint border-darkroom-shelf hover:bg-darkroom-shelf hover:text-cream-dim cursor-pointer'
            }`}
          >
            <span className="font-semibold">Latent Collapse</span>
            <span className="text-[10px] opacity-60">Neutral mean target</span>
          </button>

          <button
            type="button"
            disabled={loading || disabled}
            onClick={() => onModeChange('noise')}
            className={`py-2.5 px-3 rounded-md text-xs font-medium transition-all border flex flex-col items-center gap-1 ${
              inactive
                ? 'bg-darkroom-edge text-cream-faint border-darkroom-shelf cursor-not-allowed'
                : mode === 'noise'
                  ? 'bg-amber/12 text-amber border-amber/40 cursor-pointer'
                  : 'bg-darkroom-edge text-cream-faint border-darkroom-shelf hover:bg-darkroom-shelf hover:text-cream-dim cursor-pointer'
            }`}
          >
            <span className="font-semibold">Random Noise</span>
            <span className="text-[10px] opacity-60">High-entropy dispersion</span>
          </button>
        </div>
      </div>

      {/* ── Protect button ── */}
      <button
        type="button"
        onClick={onProtect}
        disabled={loading || disabled}
        className={`w-full py-3.5 px-6 rounded-lg text-sm flex items-center justify-center gap-2.5 ${
          inactive
            ? 'bg-darkroom-shelf text-cream-faint border border-darkroom-shelf cursor-not-allowed'
            : 'btn-amber cursor-pointer'
        }`}
      >
        {loading ? (
          <>
            <svg className="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24" aria-hidden="true">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
            </svg>
            <span>Processing…</span>
          </>
        ) : (
          <>
            <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" aria-hidden="true">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.2} d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
            </svg>
            <span>Apply Protection</span>
          </>
        )}
      </button>
    </div>
  );
}
