/**
 * OutputFormatSelector Component - Select output format
 */

import React from 'react';
import { OutputFormat, OutputFormatSelectorProps } from '../../types';

// Format options
const formatOptions = [
  {
    value: OutputFormat.FULL_TEXT,
    label: 'Texto Completo',
    description: 'Converte todos os arquivos para texto',
    icon: (
      <svg className="w-6 h-6 text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
      </svg>
    ),
  },
  {
    value: OutputFormat.VIDEO_TO_TEXT,
    label: 'Vídeo → Texto',
    description: 'Extrai áudio do vídeo e transcreve para texto',
    icon: (
      <svg className="w-6 h-6 text-purple-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z" />
      </svg>
    ),
  },
  {
    value: OutputFormat.AUDIO_TO_TEXT,
    label: 'Áudio → Texto',
    description: 'Transcreve áudio para texto em português',
    icon: (
      <svg className="w-6 h-6 text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4m-4-8a3 3 0 01-3-3V5a3 3 0 116 0v6a3 3 0 01-3 3z" />
      </svg>
    ),
  },
  {
    value: OutputFormat.IMAGE_TO_TEXT,
    label: 'Imagem → Texto',
    description: 'Extrai texto de imagens usando OCR',
    icon: (
      <svg className="w-6 h-6 text-green-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
      </svg>
    ),
  },
  {
    value: OutputFormat.PDF_TEXT,
    label: 'PDF → Texto',
    description: 'Extrai texto de documentos PDF',
    icon: (
      <svg className="w-6 h-6 text-red-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z" />
      </svg>
    ),
  },
  {
    value: OutputFormat.AUDIO_ONLY,
    label: 'Apenas Áudio',
    description: 'Extrai apenas o áudio de vídeos',
    icon: (
      <svg className="w-6 h-6 text-indigo-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19V6l12-3v13M9 19c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zm12-3c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zM9 10l12-3" />
      </svg>
    ),
  },
  {
    value: OutputFormat.OCR_ONLY,
    label: 'Apenas OCR',
    description: 'Extrai apenas texto de imagens',
    icon: (
      <svg className="w-6 h-6 text-teal-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
      </svg>
    ),
  },
  {
    value: OutputFormat.VIDEO_TO_AUDIO,
    label: 'Vídeo → Áudio',
    description: 'Extrai apenas o áudio do vídeo',
    icon: (
      <svg className="w-6 h-6 text-orange-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19V6l12-3v13M9 19c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zm12-3c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zM9 10l12-3" />
      </svg>
    ),
  },
];

/**
 * OutputFormatSelector component
 */
const OutputFormatSelector: React.FC<OutputFormatSelectorProps> = ({
  value,
  onChange,
  disabled = false,
  fileType,
}) => {
  // Filter formats based on file type if provided
  const availableFormats = fileType
    ? formatOptions.filter(format => {
        if (fileType === 'video') {
          return [OutputFormat.FULL_TEXT, OutputFormat.VIDEO_TO_TEXT, OutputFormat.VIDEO_TO_AUDIO, OutputFormat.AUDIO_ONLY].includes(format.value);
        }
        if (fileType === 'audio') {
          return [OutputFormat.FULL_TEXT, OutputFormat.AUDIO_TO_TEXT].includes(format.value);
        }
        if (fileType === 'image') {
          return [OutputFormat.FULL_TEXT, OutputFormat.IMAGE_TO_TEXT, OutputFormat.OCR_ONLY].includes(format.value);
        }
        if (fileType === 'pdf') {
          return [OutputFormat.FULL_TEXT, OutputFormat.PDF_TEXT].includes(format.value);
        }
        return true;
      })
    : formatOptions;

  return (
    <div className="space-y-4">
      <label className="block text-sm font-medium text-slate-300">
        Formato de Saída
      </label>

      <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4">
        {availableFormats.map((format) => (
          <button
            key={format.value}
            onClick={() => onChange(format.value)}
            disabled={disabled}
            className={`
              p-4 border-2 rounded-lg transition-all text-left
              ${value === format.value
                ? 'border-blue-500 bg-blue-600/10 shadow-md shadow-blue-900/20'
                : 'border-slate-600 hover:border-slate-500 hover:bg-slate-700/50 bg-slate-700/30'
              }
              ${disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}
            `}
          >
            <div className="flex items-center space-x-3 mb-2">
              {format.icon}
              <span className="font-medium text-slate-200 text-sm">
                {format.label}
              </span>
            </div>
            <p className="text-xs text-slate-400">
              {format.description}
            </p>
          </button>
        ))}
      </div>

      {/* Selected format info */}
      <div className="p-3 bg-slate-700/50 rounded-lg border border-slate-700">
        <p className="text-sm text-slate-300">
          <span className="font-medium">Formato selecionado:</span>{' '}
          {formatOptions.find(f => f.value === value)?.label || 'Nenhum'}
        </p>
      </div>
    </div>
  );
};

export default OutputFormatSelector;
