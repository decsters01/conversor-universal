/**
 * FileList Component - Display list of files with status
 */

import React from 'react';
import { FileInfo, FileType } from '../../types';
import { apiUtils } from '../../services/api';

// FileList props
interface FileListProps {
  files: FileInfo[];
  showStatus?: boolean;
  showMetadata?: boolean;
  onFileClick?: (file: FileInfo) => void;
  className?: string;
}

/**
 * Get icon for file type
 */
const getFileIcon = (fileType: FileType): React.ReactNode => {
  const iconClass = 'w-5 h-5';

  switch (fileType) {
    case FileType.VIDEO:
      return (
        <svg className={`${iconClass} text-purple-400`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z" />
        </svg>
      );
    case FileType.AUDIO:
      return (
        <svg className={`${iconClass} text-blue-400`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19V6l12-3v13M9 19c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zm12-3c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zM9 10l12-3" />
        </svg>
      );
    case FileType.IMAGE:
      return (
        <svg className={`${iconClass} text-green-400`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
        </svg>
      );
    case FileType.PDF:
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
 * Get badge class for file type
 */
const getFileTypeBadge = (fileType: FileType): string => {
  const badgeClass = 'file-badge';
  switch (fileType) {
    case FileType.VIDEO:
      return `${badgeClass} video`;
    case FileType.AUDIO:
      return `${badgeClass} audio`;
    case FileType.IMAGE:
      return `${badgeClass} image`;
    case FileType.PDF:
      return `${badgeClass} pdf`;
    default:
      return `${badgeClass} bg-slate-700 text-slate-300`;
  }
};

/**
 * Get status badge
 */
const getStatusBadge = (status: string): React.ReactNode => {
  const statusConfig: Record<string, { class: string; label: string }> = {
    pending: { class: 'bg-slate-700 text-slate-300', label: 'Pendente' },
    processing: { class: 'bg-blue-900/50 text-blue-300', label: 'Processando' },
    completed: { class: 'bg-green-900/50 text-green-300', label: 'Concluído' },
    failed: { class: 'bg-red-900/50 text-red-300', label: 'Falhou' },
  };

  const config = statusConfig[status] || statusConfig.pending;

  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${config.class}`}>
      {config.label}
    </span>
  );
};

/**
 * FileList component
 */
const FileList: React.FC<FileListProps> = ({
  files,
  showStatus = false,
  showMetadata = false,
  onFileClick,
  className = '',
}) => {
  if (files.length === 0) {
    return (
      <div className={`text-center py-8 ${className}`}>
        <svg className="w-12 h-12 text-slate-600 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M5 19a2 2 0 01-2-2V7a2 2 0 012-2h4l2 2h4a2 2 0 012 2v1M5 19h14a2 2 0 002-2v-5a2 2 0 00-2-2H9a2 2 0 00-2 2v5a2 2 0 01-2 2z" />
        </svg>
        <p className="text-slate-400">Nenhum arquivo encontrado</p>
      </div>
    );
  }

  return (
    <div className={`bg-slate-800 rounded-lg shadow overflow-hidden border border-slate-700 ${className}`}>
      {/* Header */}
      <div className="px-4 py-3 bg-slate-700/50 border-b border-slate-700">
        <h3 className="text-sm font-medium text-slate-300">
          Arquivos ({files.length})
        </h3>
      </div>

      {/* File list */}
      <ul className="divide-y divide-slate-700">
        {files.map((file) => (
          <li
            key={file.id}
            className={`
              px-4 py-3 hover:bg-slate-700/50 transition-colors
              ${onFileClick ? 'cursor-pointer' : ''}
            `}
            onClick={() => onFileClick?.(file)}
          >
            <div className="flex items-center space-x-3">
              {/* File icon */}
              <div className="flex-shrink-0">
                {getFileIcon(file.file_type)}
              </div>

              {/* File info */}
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium text-slate-100 truncate">
                  {file.name}
                </p>
                <div className="flex items-center space-x-2 mt-1">
                  <span className={getFileTypeBadge(file.file_type)}>
                    {file.extension}
                  </span>
                  <span className="text-xs text-slate-400">
                    {apiUtils.formatFileSize(file.size)}
                  </span>
                </div>
              </div>

              {/* Status */}
              {showStatus && (
                <div className="flex-shrink-0">
                  {getStatusBadge(file.status)}
                </div>
              )}
            </div>

            {/* Metadata */}
            {showMetadata && file.metadata && (
              <div className="mt-2 ml-8 text-xs text-slate-400">
                {file.metadata.duration && (
                  <span>Duração: {apiUtils.formatDuration(file.metadata.duration)}</span>
                )}
                {file.metadata.width && file.metadata.height && (
                  <span className="ml-2">
                    {file.metadata.width}x{file.metadata.height}
                  </span>
                )}
                {file.metadata.page_count && (
                  <span>{file.metadata.page_count} páginas</span>
                )}
              </div>
            )}

            {/* Error message */}
            {file.error && (
              <div className="mt-2 ml-8 text-xs text-red-400">
                Erro: {file.error}
              </div>
            )}
          </li>
        ))}
      </ul>
    </div>
  );
};

export default FileList;
