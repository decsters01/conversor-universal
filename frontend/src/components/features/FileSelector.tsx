/**
 * FileSelector Component - Select individual files via native dialog (absolute paths)
 */

import React, { useState } from 'react';
import { FileSelectorProps } from '../../types';
import { folderApi } from '../../services/api';
import Button from '../common/Button';

/**
 * FileSelector component
 *
 * Uses OS native file picker so the backend receives absolute paths.
 * The HTML File API only exposes basenames, which fail server-side validation.
 */
const FileSelector: React.FC<FileSelectorProps> = ({
  onFilesSelect,
  disabled = false,
}) => {
  const [selectedPaths, setSelectedPaths] = useState<string[]>([]);
  const [browsing, setBrowsing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleBrowse = async () => {
    setBrowsing(true);
    setError(null);

    try {
      const result = await folderApi.browseFiles('Selecionar Arquivos');
      if (result.cancelled || !result.paths.length) {
        return;
      }

      setSelectedPaths(result.paths);
      onFilesSelect(result.paths);
    } catch (err: unknown) {
      const raw = err instanceof Error ? err.message : 'Erro ao abrir seletor de arquivos.';
      const message =
        /not found/i.test(raw)
          ? 'Endpoint de seleção não encontrado. Reinicie o backend (start.bat) e tente de novo.'
          : raw;
      setError(message);
    } finally {
      setBrowsing(false);
    }
  };

  const handleRemoveFile = (index: number) => {
    const next = selectedPaths.filter((_, i) => i !== index);
    setSelectedPaths(next);
    onFilesSelect(next);
  };

  const handleClearAll = () => {
    setSelectedPaths([]);
    onFilesSelect([]);
    setError(null);
  };

  const getFileIcon = (filePath: string) => {
    const name = filePath.split(/[/\\]/).pop() || filePath;
    const ext = name.toLowerCase().split('.').pop();
    const iconClass = 'w-5 h-5';

    if (['mp4', 'avi', 'mkv', 'mov', 'wmv', 'flv', 'webm', 'm4v'].includes(ext || '')) {
      return (
        <svg className={`${iconClass} text-purple-400`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z" />
        </svg>
      );
    }

    if (['mp3', 'wav', 'flac', 'aac', 'ogg', 'wma', 'm4a', 'opus'].includes(ext || '')) {
      return (
        <svg className={`${iconClass} text-blue-400`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19V6l12-3v13M9 19c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zm12-3c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zM9 10l12-3" />
        </svg>
      );
    }

    if (['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp', 'tiff', 'tif'].includes(ext || '')) {
      return (
        <svg className={`${iconClass} text-green-400`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
        </svg>
      );
    }

    if (ext === 'pdf') {
      return (
        <svg className={`${iconClass} text-red-400`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z" />
        </svg>
      );
    }

    return (
      <svg className={`${iconClass} text-slate-400`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
      </svg>
    );
  };

  const displayName = (filePath: string) => filePath.split(/[/\\]/).pop() || filePath;
  const isBusy = disabled || browsing;

  return (
    <div className="space-y-4">
      <label className="block text-sm font-medium text-slate-300">
        Arquivos
      </label>

      <div className="flex flex-wrap gap-2">
        <Button
          variant="primary"
          onClick={handleBrowse}
          disabled={isBusy}
          loading={browsing}
        >
          Selecionar Arquivos
        </Button>
        {selectedPaths.length > 0 && (
          <Button
            variant="secondary"
            onClick={handleClearAll}
            disabled={isBusy}
          >
            Limpar
          </Button>
        )}
      </div>

      {error && (
        <p className="text-sm text-red-400">{error}</p>
      )}

      {selectedPaths.length > 0 && (
        <div className="bg-slate-800 border border-slate-700 rounded-lg overflow-hidden">
          <div className="px-4 py-3 bg-slate-700/50 border-b border-slate-700 flex justify-between items-center">
            <span className="text-sm font-medium text-slate-300">
              Arquivos selecionados ({selectedPaths.length})
            </span>
          </div>

          <ul className="divide-y divide-slate-700 max-h-60 overflow-y-auto">
            {selectedPaths.map((filePath, index) => (
              <li key={filePath} className="px-4 py-3 flex items-center justify-between gap-3">
                <div className="flex items-center space-x-3 min-w-0">
                  {getFileIcon(filePath)}
                  <div className="min-w-0">
                    <p className="text-sm font-medium text-slate-100 truncate">
                      {displayName(filePath)}
                    </p>
                    <p className="text-xs text-slate-400 truncate" title={filePath}>
                      {filePath}
                    </p>
                  </div>
                </div>
                <button
                  onClick={() => handleRemoveFile(index)}
                  className="text-slate-500 hover:text-red-400 shrink-0"
                  disabled={isBusy}
                  type="button"
                  aria-label={`Remover ${displayName(filePath)}`}
                >
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              </li>
            ))}
          </ul>
        </div>
      )}

      <p className="text-xs text-slate-500">
        Selecione um ou mais arquivos pelo diálogo nativo (caminhos absolutos).
      </p>
    </div>
  );
};

export default FileSelector;
