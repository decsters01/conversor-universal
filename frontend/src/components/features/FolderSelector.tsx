/**
 * FolderSelector Component - Select input folder with recursive scan
 */

import React, { useState } from 'react';
import { folderApi, apiUtils } from '../../services/api';
import { FolderValidation, FolderSelectorProps } from '../../types';
import Button from '../common/Button';

/**
 * FolderSelector component
 */
const FolderSelector: React.FC<FolderSelectorProps> = ({
  onFolderSelect,
  disabled = false,
}) => {
  const [folderPath, setFolderPath] = useState('');
  const [validation, setValidation] = useState<FolderValidation | null>(null);
  const [loading, setLoading] = useState(false);
  const [browsing, setBrowsing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const validatePath = async (path: string) => {
    if (!path.trim()) {
      setError('Por favor, selecione ou insira o caminho da pasta.');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const result = await folderApi.validateFolder(path);
      setValidation(result);

      if (result.valid) {
        onFolderSelect(path, result);
      } else {
        setError(result.error || 'Pasta inválida.');
      }
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Erro ao validar pasta.';
      setError(message);
      setValidation(null);
    } finally {
      setLoading(false);
    }
  };

  const handlePathChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setFolderPath(e.target.value);
    setValidation(null);
    setError(null);
  };

  const handleValidate = async () => {
    await validatePath(folderPath);
  };

  const handleBrowse = async () => {
    setBrowsing(true);
    setError(null);

    try {
      const result = await folderApi.browseFolder('Selecionar Pasta de Entrada');
      if (result.cancelled || !result.path) {
        return;
      }

      setFolderPath(result.path);
      setValidation(null);
      await validatePath(result.path);
    } catch (err: unknown) {
      const raw = err instanceof Error ? err.message : 'Erro ao abrir seletor de pastas.';
      const message =
        /not found/i.test(raw)
          ? 'Endpoint de seleção não encontrado. Reinicie o backend (start.bat) e tente de novo.'
          : raw;
      setError(message);
    } finally {
      setBrowsing(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !loading && !browsing) {
      handleValidate();
    }
  };

  const isBusy = disabled || loading || browsing;
  const discoveredFiles = validation?.files ?? [];

  return (
    <div className="space-y-4">
      <label className="block text-sm font-medium text-slate-300">
        Pasta de Entrada
      </label>

      <div className="flex flex-wrap gap-2">
        <Button
          variant="primary"
          onClick={handleBrowse}
          loading={browsing}
          disabled={isBusy}
        >
          Selecionar Pasta
        </Button>
        <input
          type="text"
          value={folderPath}
          onChange={handlePathChange}
          onKeyDown={handleKeyPress}
          placeholder="C:\Users\...\pasta"
          disabled={isBusy}
          className="flex-1 min-w-[200px] px-4 py-2 bg-slate-700 border border-slate-600 rounded-lg text-slate-100 placeholder-slate-400 focus:ring-2 focus:ring-blue-500 focus:border-blue-500 disabled:bg-slate-800 disabled:text-slate-500 disabled:cursor-not-allowed"
        />
        <Button
          variant="secondary"
          onClick={handleValidate}
          loading={loading && !browsing}
          disabled={isBusy || !folderPath.trim()}
        >
          Validar
        </Button>
      </div>

      {error && (
        <div className="p-3 bg-red-900/30 border border-red-700 rounded-lg">
          <p className="text-sm text-red-300">{error}</p>
        </div>
      )}

      {validation && validation.valid && (
        <div className="space-y-3">
          <div className="p-4 bg-green-900/30 border border-green-700 rounded-lg">
            <div className="flex items-center mb-2">
              <svg className="w-5 h-5 text-green-400 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
              </svg>
              <span className="font-medium text-green-300">Pasta válida</span>
            </div>

            <p className="text-xs text-green-400/80 mb-3">
              Busca recursiva: inclui arquivos em todas as subpastas
            </p>

            <div className="grid grid-cols-2 gap-4 mt-3">
              <div>
                <p className="text-sm text-slate-400">Arquivos encontrados</p>
                <p className="text-lg font-semibold text-slate-100">
                  {validation.supported_files}
                </p>
              </div>
              <div>
                <p className="text-sm text-slate-400">Pasta</p>
                <p className="text-sm font-medium text-slate-100 break-all">
                  {validation.path || folderPath}
                </p>
              </div>
            </div>

            {validation.files_by_type && Object.keys(validation.files_by_type).length > 0 && (
              <div className="mt-4">
                <p className="text-sm text-slate-400 mb-2">Tipos de arquivo:</p>
                <div className="flex flex-wrap gap-2">
                  {Object.entries(validation.files_by_type).map(([type, count]) => (
                    <span
                      key={type}
                      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium file-badge ${type}`}
                    >
                      {type}: {count}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>

          {discoveredFiles.length > 0 && (
            <div className="bg-slate-800 border border-slate-700 rounded-lg overflow-hidden">
              <div className="px-4 py-3 bg-slate-700/50 border-b border-slate-700">
                <span className="text-sm font-medium text-slate-300">
                  Arquivos para converter ({discoveredFiles.length})
                </span>
              </div>
              <ul className="divide-y divide-slate-700 max-h-72 overflow-y-auto">
                {discoveredFiles.map((file) => (
                  <li key={file.path} className="px-4 py-3 flex items-start justify-between gap-3">
                    <div className="min-w-0">
                      <p className="text-sm font-medium text-slate-100 truncate">{file.name}</p>
                      <p className="text-xs text-slate-400 break-all">{file.relative_path}</p>
                    </div>
                    <div className="shrink-0 text-right">
                      <span className={`inline-flex items-center px-2 py-0.5 rounded text-xs file-badge ${file.type}`}>
                        {file.type}
                      </span>
                      <p className="text-xs text-slate-500 mt-1">
                        {apiUtils.formatFileSize(file.size)}
                      </p>
                    </div>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}

      <p className="text-xs text-slate-500">
        Clique em &quot;Selecionar Pasta&quot; para escolher a pasta com os itens.
        O sistema busca recursivamente em todas as subpastas e lista os arquivos abaixo.
      </p>
    </div>
  );
};

export default FolderSelector;
