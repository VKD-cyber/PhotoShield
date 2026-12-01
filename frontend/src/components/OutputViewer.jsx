import React, { useState } from 'react';

export default function OutputViewer({
  protectedImage,
  heatmapImage,
  showHeatmap = false,
  onToggleHeatmap,
  onReset,
}) {
  const [isZoomed, setIsZoomed] = useState(false);

  const toSrc = (str) => {
    if (!str) return '';
    return str.startsWith('data:') ? str : `data:image/png;base64,${str}`;
  };

  const protectedSrc = toSrc(protectedImage);
  const heatmapSrc = toSrc(heatmapImage);

  const downloadPng = (base64, filename = 'photoshield_protected.png') => {
    if (!base64) return;
    try {
      const raw = base64.includes(',') ? base64.split(',')[1] : base64;
      const bytes = atob(raw);
      const arr = new Uint8Array(bytes.length);
      for (let i = 0; i < bytes.length; i++) arr[i] = bytes.charCodeAt(i);
      const blob = new Blob([arr], { type: 'image/png' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      setTimeout(() => URL.revokeObjectURL(url), 2000);
    } catch {
      const a = document.createElement('a');
      a.href = toSrc(base64);
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
    }
  };

  return (
    <div className="flex flex-col gap-5 animate-fade-in">
      {/* ── Header ── */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div className="flex items-center gap-2.5">
          <svg className="w-5 h-5 text-fixer" fill="none" viewBox="0 0 24 24" stroke="currentColor" aria-hidden="true">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M5 13l4 4L19 7" />
          </svg>
          <div>
            <h2 className="text-sm font-semibold text-cream">
              Protection applied
            </h2>
            <p className="text-[11px] text-cream-faint mt-0.5">
              {showHeatmap ? 'Perturbation delta visualization' : 'Ready for download'}
            </p>
          </div>
        </div>

        {/* View toggle */}
        <div className="flex items-center p-1 rounded-md bg-darkroom border border-darkroom-edge self-start sm:self-auto">
          <button
            type="button"
            onClick={() => onToggleHeatmap(false)}
            className={`px-3 py-1.5 rounded text-xs font-medium transition-all cursor-pointer ${
              !showHeatmap
                ? 'bg-amber/15 text-amber'
                : 'text-cream-faint hover:text-cream-dim'
            }`}
          >
            Protected
          </button>
          <button
            type="button"
            onClick={() => onToggleHeatmap(true)}
            disabled={!heatmapImage}
            className={`px-3 py-1.5 rounded text-xs font-medium transition-all cursor-pointer ${
              showHeatmap
                ? 'bg-amber/15 text-amber'
                : 'text-cream-faint hover:text-cream-dim'
            }`}
          >
            Heatmap
          </button>
        </div>
      </div>

      {/* ── Image display ── */}
      <div className="relative group image-matte rounded-lg overflow-hidden">
        {/* Top badges */}
        <div className="absolute top-3 left-3 z-20 flex items-center gap-2">
          <span className="px-2 py-1 rounded text-[10px] font-mono font-medium bg-darkroom/90 border border-darkroom-edge text-cream-dim">
            {showHeatmap ? 'Heatmap' : 'Protected'}
          </span>
          <span className="px-2 py-0.5 rounded text-[10px] font-mono text-amber bg-darkroom/90 border border-darkroom-edge">
            Lossless PNG
          </span>
        </div>

        {/* Zoom toggle */}
        <button
          type="button"
          onClick={() => setIsZoomed(!isZoomed)}
          className="absolute top-3 right-3 z-20 p-1.5 rounded-md bg-darkroom-tray hover:bg-darkroom-shelf text-cream-dim hover:text-cream border border-darkroom-edge transition-all cursor-pointer"
          aria-label={isZoomed ? 'Shrink' : 'Expand'}
        >
          {isZoomed ? (
            <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" aria-hidden="true">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          ) : (
            <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" aria-hidden="true">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 8V4m0 0h4M4 4l5 5m11-1V4m0 0h-4m4 0l-5 5M4 16v4m0 0h4m-4 0l5-5m11 5l-5-5m5 5v-4m0 4h-4" />
            </svg>
          )}
        </button>

        {/* Images with crossfade */}
        <div className={`relative w-full flex items-center justify-center p-4 sm:p-6 bg-darkroom transition-all ${
          isZoomed ? 'min-h-[550px] max-h-[85vh]' : 'min-h-[380px] max-h-[500px]'
        }`}>
          <div className={`w-full h-full flex items-center justify-center transition-opacity duration-300 ${
            !showHeatmap ? 'opacity-100 relative' : 'opacity-0 pointer-events-none absolute inset-0'
          }`}>
            {protectedSrc ? (
              <img src={protectedSrc} alt="Protected result" className="max-h-[460px] max-w-full object-contain rounded animate-develop" />
            ) : (
              <span className="text-cream-faint text-xs">No image</span>
            )}
          </div>

          <div className={`w-full h-full flex items-center justify-center transition-opacity duration-300 ${
            showHeatmap ? 'opacity-100 relative' : 'opacity-0 pointer-events-none absolute inset-0'
          }`}>
            {heatmapSrc ? (
              <img src={heatmapSrc} alt="Perturbation heatmap" className="max-h-[460px] max-w-full object-contain rounded" />
            ) : (
              <span className="text-cream-faint text-xs">Heatmap not available</span>
            )}
          </div>
        </div>

        {/* Heatmap legend */}
        {showHeatmap && (
          <div className="px-4 py-2.5 bg-darkroom-tray border-t border-darkroom-edge flex items-center justify-between text-xs text-cream-faint">
            <span className="font-mono">Perturbation amplitude</span>
            <div className="flex items-center gap-2">
              <span className="font-mono text-[10px]">0</span>
              <div className="w-24 sm:w-36 h-2 rounded-sm bg-gradient-to-r from-blue-900 via-amber to-spill" />
              <span className="font-mono text-[10px]">+ε</span>
            </div>
          </div>
        )}
      </div>

      {/* ── Action bar ── */}
      <div className="flex flex-col sm:flex-row items-center justify-between gap-3">
        <div className="flex items-center gap-2 w-full sm:w-auto">
          {onReset && (
            <button
              type="button"
              onClick={onReset}
              className="btn-secondary w-full sm:w-auto px-4 py-2.5 rounded-lg text-xs flex items-center justify-center gap-2 cursor-pointer"
            >
              <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" aria-hidden="true">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
              </svg>
              <span>New image</span>
            </button>
          )}

          {heatmapImage && (
            <button
              type="button"
              onClick={() => downloadPng(heatmapImage, 'photoshield_heatmap.png')}
              className="btn-secondary w-full sm:w-auto px-4 py-2.5 rounded-lg text-xs flex items-center justify-center gap-2 cursor-pointer"
            >
              <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" aria-hidden="true">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
              </svg>
              <span>Save heatmap</span>
            </button>
          )}
        </div>

        <button
          type="button"
          onClick={() => downloadPng(protectedImage, 'photoshield_protected.png')}
          className="btn-amber w-full sm:w-auto px-6 py-3 rounded-lg text-sm flex items-center justify-center gap-2.5 cursor-pointer"
        >
          <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" aria-hidden="true">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
          </svg>
          <span>Download protected image</span>
        </button>
      </div>
    </div>
  );
}
