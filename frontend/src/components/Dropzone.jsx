import React, { useRef, useState } from 'react';

export default function Dropzone({ onFileSelect, preview, file, onClear }) {
  const fileInputRef = useRef(null);
  const [isDragging, setIsDragging] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');

  const formatSize = (bytes) => {
    if (!bytes && bytes !== 0) return '';
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
  };

  const validate = (f) => {
    setErrorMsg('');
    if (!f) return;
    if (!['image/png', 'image/jpeg'].includes(f.type)) {
      setErrorMsg('PNG or JPEG only.');
      return;
    }
    onFileSelect(f);
  };

  const onDragOver = (e) => { e.preventDefault(); e.stopPropagation(); setIsDragging(true); };
  const onDragLeave = (e) => { e.preventDefault(); e.stopPropagation(); setIsDragging(false); };
  const onDrop = (e) => {
    e.preventDefault(); e.stopPropagation(); setIsDragging(false);
    if (e.dataTransfer.files?.length) validate(e.dataTransfer.files[0]);
  };
  const browse = () => { if (fileInputRef.current) { fileInputRef.current.value = ''; fileInputRef.current.click(); } };

  return (
    <div className="flex flex-col gap-3">
      {preview ? (
        /* ── Preview ── */
        <div className="relative group image-matte rounded-lg overflow-hidden">
          <div className="relative w-full aspect-[4/3] max-h-80 flex items-center justify-center p-3 bg-darkroom">
            <img
              src={preview}
              alt="Source preview"
              className="max-h-full max-w-full object-contain rounded animate-develop"
            />

            {/* Clear */}
            <button
              type="button"
              onClick={onClear}
              className="absolute top-3 right-3 p-1.5 rounded-md bg-darkroom-tray hover:bg-spill/80 text-cream-dim hover:text-cream border border-darkroom-edge hover:border-spill/60 transition-all cursor-pointer z-10"
              aria-label="Remove image"
            >
              <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" aria-hidden="true">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>

            {/* File info bar */}
            <div className="absolute bottom-3 left-3 right-3 flex items-center justify-between text-xs px-3 py-2 rounded-md bg-darkroom/90 border border-darkroom-edge">
              <div className="flex items-center gap-2 truncate pr-2 text-cream-dim">
                <svg className="w-3.5 h-3.5 text-amber shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" aria-hidden="true">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
                </svg>
                <span className="truncate">{file?.name || 'Image'}</span>
              </div>
              <span className="font-mono text-amber shrink-0">{file ? formatSize(file.size) : ''}</span>
            </div>
          </div>
        </div>
      ) : (
        /* ── Drop zone ── */
        <div
          onDragOver={onDragOver}
          onDragLeave={onDragLeave}
          onDrop={onDrop}
          onClick={browse}
          role="button"
          tabIndex={0}
          onKeyDown={(e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); browse(); } }}
          className={`cursor-pointer rounded-lg border-2 border-dashed transition-all p-8 sm:p-12 flex flex-col items-center justify-center text-center ${
            isDragging
              ? 'border-amber bg-amber-wash'
              : 'border-darkroom-shelf hover:border-amber/50 bg-darkroom'
          }`}
        >
          {/* Upload icon */}
          <div className="mb-4">
            <svg
              className={`w-10 h-10 transition-colors ${isDragging ? 'text-amber-light' : 'text-cream-faint'}`}
              fill="none" viewBox="0 0 24 24" stroke="currentColor" aria-hidden="true"
            >
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5}
                d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
              />
            </svg>
          </div>

          <p className="text-sm font-medium text-cream mb-1">
            {isDragging ? 'Release to upload' : 'Drop your image here'}
          </p>
          <p className="text-xs text-cream-faint">
            or <span className="text-amber underline underline-offset-4 cursor-pointer">browse files</span>
          </p>

          <div className="mt-5 flex items-center gap-2 text-[11px] font-mono text-cream-faint">
            <span className="px-2 py-0.5 rounded bg-darkroom-edge border border-darkroom-shelf">PNG</span>
            <span className="px-2 py-0.5 rounded bg-darkroom-edge border border-darkroom-shelf">JPEG</span>
            <span className="text-cream-dim">up to 15 MB</span>
          </div>
        </div>
      )}

      <input
        ref={fileInputRef}
        type="file"
        accept=".png,.jpg,.jpeg,image/png,image/jpeg"
        onChange={(e) => { if (e.target.files?.length) validate(e.target.files[0]); }}
        className="hidden"
      />

      {errorMsg && (
        <div className="flex items-center gap-2 px-3 py-2 rounded-md bg-spill-dim border border-spill/30 text-xs text-cream animate-fade-in">
          <svg className="w-3.5 h-3.5 text-spill shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" aria-hidden="true">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
          </svg>
          <span>{errorMsg}</span>
        </div>
      )}
    </div>
  );
}
