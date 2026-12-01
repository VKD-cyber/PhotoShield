import React, { useState, useEffect } from 'react';
import { protectImage, checkHealth } from './api';
import Dropzone from './components/Dropzone';
import Controls from './components/Controls';
import MetricsBadge from './components/MetricsBadge';
import OutputViewer from './components/OutputViewer';

export default function App() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [epsilon, setEpsilon] = useState(16);
  const [mode, setMode] = useState('gray');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [showHeatmap, setShowHeatmap] = useState(false);
  const [error, setError] = useState('');
  const [backendStatus, setBackendStatus] = useState('checking');

  useEffect(() => {
    let mounted = true;
    checkHealth()
      .then(() => { if (mounted) setBackendStatus('online'); })
      .catch(() => { if (mounted) setBackendStatus('offline'); });
    return () => { mounted = false; };
  }, []);

  const handleFileSelect = (selectedFile) => {
    if (preview) URL.revokeObjectURL(preview);
    setFile(selectedFile);
    setError('');
    setPreview(URL.createObjectURL(selectedFile));
    setResult(null);
    setShowHeatmap(false);
  };

  const handleClear = () => {
    if (preview) URL.revokeObjectURL(preview);
    setFile(null);
    setPreview(null);
    setResult(null);
    setShowHeatmap(false);
    setError('');
  };

  const handleProtect = async () => {
    if (!file) {
      setError('Select an image first.');
      return;
    }
    try {
      setLoading(true);
      setError('');
      const data = await protectImage(file, epsilon, mode);
      setResult(data);
      setShowHeatmap(false);
    } catch (err) {
      setError(err.message || 'Protection failed. Check that the backend is running.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex flex-col">
      {/* ── Header ── */}
      <header className="w-full border-b border-darkroom-edge bg-darkroom sticky top-0 z-50">
        <div className="max-w-6xl mx-auto px-5 h-14 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <svg className="w-5 h-5 text-amber" viewBox="0 0 24 24" fill="none" aria-hidden="true">
              <path
                d="M12 2L3 6.5v6c0 5.55 3.84 10.74 9 12 5.16-1.26 9-6.45 9-12v-6L12 2z"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
              <path d="M9 12l2 2 4-4" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
            <span className="text-sm font-semibold tracking-[0.08em] uppercase font-mono text-cream">
              PhotoShield
            </span>
          </div>


        </div>
      </header>

      {/* ── Main ── */}
      <main className="flex-1 max-w-6xl w-full mx-auto px-5 py-8 md:py-12">

        {/* Error */}
        {error && (
          <div className="mb-6 px-4 py-3 rounded-lg bg-spill-dim border border-spill/30 text-sm flex items-center justify-between gap-3 animate-fade-in">
            <div className="flex items-center gap-2.5">
              <svg className="w-4 h-4 text-spill shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" aria-hidden="true">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              <span className="text-cream">{error}</span>
            </div>
            <button
              type="button"
              onClick={() => setError('')}
              className="text-cream-faint hover:text-cream p-1 rounded transition-colors cursor-pointer"
              aria-label="Dismiss error"
            >
              <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" aria-hidden="true">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>
        )}

        {!result ? (
          /* ── Upload + Configure ── */
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 lg:gap-8 items-start">
            {/* Image area */}
            <div className="lg:col-span-7">
              <div className="surface-tray rounded-xl p-5 md:p-6">
                <h2 className="text-sm font-semibold text-cream mb-4">Select image</h2>
                <Dropzone
                  file={file}
                  preview={preview}
                  onFileSelect={handleFileSelect}
                  onClear={handleClear}
                />
              </div>
            </div>

            {/* Controls */}
            <div className="lg:col-span-5">
              <h2 className="text-sm font-semibold text-cream mb-4">Configure protection</h2>
              <Controls
                epsilon={epsilon}
                onEpsilonChange={setEpsilon}
                mode={mode}
                onModeChange={setMode}
                onProtect={handleProtect}
                loading={loading}
                disabled={!file}
              />
            </div>
          </div>
        ) : (
          /* ── Results ── */
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 lg:gap-8 items-start animate-fade-in">
            <div className="lg:col-span-8 flex flex-col gap-6">
              <div className="surface-tray rounded-xl p-5 md:p-6">
                <OutputViewer
                  protectedImage={result.protected_image}
                  heatmapImage={result.heatmap_image}
                  showHeatmap={showHeatmap}
                  onToggleHeatmap={setShowHeatmap}
                  onReset={handleClear}
                />
              </div>

              {result.metrics && (
                <div className="surface-tray rounded-xl p-5 md:p-6">
                  <MetricsBadge metrics={result.metrics} />
                </div>
              )}
            </div>

            <div className="lg:col-span-4 flex flex-col gap-4">
              <div className="surface-shelf rounded-lg px-4 py-3">
                <p className="text-xs text-cream-dim leading-relaxed">
                  Adjust strength or strategy below, then re-apply to recalculate.
                </p>
              </div>
              <Controls
                epsilon={epsilon}
                onEpsilonChange={setEpsilon}
                mode={mode}
                onModeChange={setMode}
                onProtect={handleProtect}
                loading={loading}
                disabled={!file}
              />
            </div>
          </div>
        )}
      </main>

      {/* ── Footer ── */}
      <footer className="w-full border-t border-darkroom-edge mt-auto py-5">
        <div className="max-w-6xl mx-auto px-5 flex flex-col sm:flex-row items-center justify-between gap-2 text-xs text-cream-faint">
          <span>PhotoShield — protecting images from AI manipulation</span>
          <span className="font-mono text-cream-dim">PGD adversarial perturbations</span>
        </div>
      </footer>
    </div>
  );
}
