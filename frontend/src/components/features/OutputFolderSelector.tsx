/**
 * OutputFolderSelector Component - Select output directory
 */

import React, { useState } from 'react';
import { folderApi } from '../../services/api';
import { OutputFolderSelectorProps } from '../../types';
import Button from '../common/Button';

const OutputFolderSelector: React.FC<OutputFolderSelectorProps> = ({
  onDirectoryChange,
  disabled = false,
}) => {
  const [inputValue, setInputValue] = useState<string>('');
  const [error, setError] = useState<string | null>(null);
  const [isValid, setIsValid] = useState<boolean | null>(null);
  const [browsing, setBrowsing] = useState(false);

  const applyPath = (path: string) => {
    const trimmed = path.trim();
    if (!trimmed) {
      setError('Selecione ou digite um caminho de pasta');
      setIsValid(false);
      return;
    }

    setInputValue(trimmed);
    setIsValid(true);
    setError(null);
    onDirectoryChange(trimmed);
  };

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const value = e.target.value;
    setInputValue(value);
    setError(null);
    setIsValid(null);

    if (value.trim()) {
      onDirectoryChange(value.trim());
    }
  };

  const handleValidate = () => {
    applyPath(inputValue);
  };

  const handleBrowse = async () => {
    setBrowsing(true);
    setError(null);

    try {
      const result = await folderApi.browseFolder('Selecionar Pasta de Destino');
      if (result.cancelled || !result.path) {
        return;
      }
      applyPath(result.path);
    } catch (err: unknown) {
      const raw = err instanceof Error ? err.message : 'Erro ao abrir seletor de pastas.';
      const message =
        /not found/i.test(raw)
          ? 'Endpoint de seleção não encontrado. Reinicie o backend (start.bat) e tente de novo.'
          : raw;
      setError(message);
      setIsValid(false);
    } finally {
      setBrowsing(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !browsing) {
      handleValidate();
    }
  };

  const isBusy = disabled || browsing;

  return (
    <div className="space-y-2">
      <label className="block text-sm font-medium text-slate-300">
        Pasta de Destino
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
          value={inputValue}
          onChange={handleInputChange}
          onKeyDown={handleKeyDown}
          placeholder="Ex: C:\Users\SeuNome\Documents\Conversões"
          disabled={isBusy}
          className={`
            flex-1 min-w-[200px] px-4 py-3 bg-slate-700/50 border rounded-lg text-slate-200
            placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-500
            focus:border-transparent transition-colors
            ${isValid === true ? 'border-green-500' : isValid === false ? 'border-red-500' : 'border-slate-600'}
            ${isBusy ? 'opacity-50 cursor-not-allowed' : ''}
          `}
        />
        <Button
          variant="secondary"
          onClick={handleValidate}
          disabled={isBusy || !inputValue.trim()}
        >
          Validar
        </Button>
      </div>

      {error && (
        <p className="text-sm text-red-400">{error}</p>
      )}

      {isValid && (
        <div className="flex items-center gap-2">
          <svg className="w-4 h-4 text-green-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
          </svg>
          <p className="text-sm text-green-400">Pasta de destino selecionada</p>
        </div>
      )}

      <p className="text-xs text-slate-400">
        Clique em &quot;Selecionar Pasta&quot; para escolher onde salvar os arquivos convertidos.
      </p>
    </div>
  );
};

export default OutputFolderSelector;
