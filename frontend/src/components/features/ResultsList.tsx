/**
 * ResultsList Component - Display conversion results
 */

import React from 'react';
import { ConversionResult, ResultsListProps } from '../../types';
import { apiUtils } from '../../services/api';
import Button from '../common/Button';

/**
 * Get icon for file type
 */
const getFileTypeIcon = (fileType: string): React.ReactNode => {
  const iconClass = 'w-5 h-5';

  switch (fileType) {
    case 'video':
      return (
        <svg className={`${iconClass} text-purple-400`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z" />
        </svg>
      );
    case 'audio':
      return (
        <svg className={`${iconClass} text-blue-400`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19V6l12-3v13M9 19c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zm12-3c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zM9 10l12-3" />
        </svg>
      );
    case 'image':
      return (
        <svg className={`${iconClass} text-green-400`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
        </svg>
      );
    case 'pdf':
      return (
        <svg className={`${iconClass} text-red-400`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z" />
        </svg>
      );
    default:
      return (
        <svg className={`${iconClass} text-slate-400`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
        </svg>
      );
  }
};

/**
 * ResultsList component
 */
const ResultsList: React.FC<ResultsListProps> = ({
  results,
  onDownload,
  onDownloadAll,
}) => {
  if (results.length === 0) {
    return (
      <div className="bg-slate-800 rounded-xl shadow-lg shadow-slate-900/50 p-12 text-center border border-slate-700">
        <svg className="w-16 h-16 text-slate-600 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M5 19a2 2 0 01-2-2V7a2 2 0 012-2h4l2 2h4a2 2 0 012 2v1M5 19h14a2 2 0 002-2v-5a2 2 0 00-2-2H9a2 2 0 00-2 2v5a2 2 0 01-2 2z" />
        </svg>
        <p className="text-slate-400">Nenhum resultado encontrado</p>
        <Button
          variant="primary"
          className="mt-4"
          onClick={onDownloadAll}
          disabled
        >
          Baixar Todos (ZIP)
        </Button>
      </div>
    );
  }

  return (
    <div className="bg-slate-800 rounded-xl shadow-lg shadow-slate-900/50 overflow-hidden border border-slate-700">
      {/* Header */}
      <div className="px-6 py-4 border-b border-slate-700 flex justify-between items-center">
        <h2 className="text-lg font-semibold text-slate-100">
          Arquivos Convertidos ({results.length})
        </h2>
        <Button
          variant="primary"
          onClick={onDownloadAll}
        >
          <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
          </svg>
          Baixar Todos (ZIP)
        </Button>
      </div>

      {/* Results list */}
      <ul className="divide-y divide-slate-700">
        {results.map((result) => (
          <li key={result.id} className="px-6 py-4 hover:bg-slate-700/50">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-4">
                {getFileTypeIcon(result.file_type)}
                <div>
                  <p className="font-medium text-slate-100">
                    {result.original_filename}
                  </p>
                  <p className="text-sm text-slate-400">
                    Convertido para: {result.output_filename}
                  </p>
                </div>
              </div>

              <div className="flex items-center space-x-4">
                {/* Processing time */}
                {result.processing_time && (
                  <span className="text-sm text-slate-400">
                    {apiUtils.formatDuration(result.processing_time)}
                  </span>
                )}

                {/* Status */}
                {result.error ? (
                  <span className="text-sm text-red-400 font-medium">
                    Erro
                  </span>
                ) : (
                  <span className="text-sm text-green-400 font-medium">
                    Sucesso
                  </span>
                )}

                {/* Download button */}
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => onDownload?.(result.id)}
                  disabled={!!result.error}
                >
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                  </svg>
                </Button>
              </div>
            </div>

            {/* Error message */}
            {result.error && (
              <div className="mt-2 ml-9 p-2 bg-red-900/30 rounded text-sm text-red-400">
                {result.error}
              </div>
            )}
          </li>
        ))}
      </ul>
    </div>
  );
};

export default ResultsList;
