/**
 * Results Page - Display conversion results
 */

import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { conversionApi, apiUtils } from '../services/api';
import { ConversionDetail, ConversionResult, ConversionStatus } from '../types';
import Button from '../components/common/Button';
import ProgressBar from '../components/common/ProgressBar';

/**
 * Results page component
 */
const Results: React.FC = () => {
  const { conversionId } = useParams<{ conversionId: string }>();
  const navigate = useNavigate();

  const [conversion, setConversion] = useState<ConversionDetail | null>(null);
  const [results, setResults] = useState<ConversionResult[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Fetch conversion details
  useEffect(() => {
    const fetchData = async () => {
      if (!conversionId) return;

      try {
        setLoading(true);
        const [convData, resultsData] = await Promise.all([
          conversionApi.getConversion(conversionId),
          conversionApi.getResults(conversionId),
        ]);

        setConversion(convData);
        setResults(resultsData.results);
      } catch (err: any) {
        setError(err.message || 'Erro ao carregar resultados.');
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [conversionId]);

  // Handle download single result
  const handleDownloadResult = async (resultId: string) => {
    try {
      const blob = await conversionApi.downloadResult(resultId);
      const result = results.find(r => r.id === resultId);

      if (result) {
        // Create download link
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = result.output_filename;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
      }
    } catch (err: any) {
      setError(err.message || 'Erro ao baixar arquivo.');
    }
  };

  // Handle download all results
  const handleDownloadAll = async () => {
    if (!conversionId) return;

    try {
      const blob = await conversionApi.downloadAllResults(conversionId);

      // Create download link
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `conversao_${conversionId}.zip`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
    } catch (err: any) {
      setError(err.message || 'Erro ao baixar arquivo ZIP.');
    }
  };

  // Get file type icon
  const getFileTypeIcon = (fileType: string) => {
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

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto mb-4"></div>
          <p className="text-slate-400">Carregando resultados...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="max-w-2xl mx-auto">
        <div className="bg-red-900/30 border border-red-700 rounded-lg p-6">
          <h2 className="text-lg font-semibold text-red-300 mb-2">Erro</h2>
          <p className="text-red-400">{error}</p>
          <Button
            variant="secondary"
            className="mt-4"
            onClick={() => navigate('/')}
          >
            Voltar ao Início
          </Button>
        </div>
      </div>
    );
  }

  if (!conversion) {
    return (
      <div className="max-w-2xl mx-auto">
        <div className="bg-slate-800 border border-slate-700 rounded-lg p-6">
          <h2 className="text-lg font-semibold text-slate-200 mb-2">Conversão não encontrada</h2>
          <Button
            variant="secondary"
            onClick={() => navigate('/')}
          >
            Voltar ao Início
          </Button>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto">
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-slate-50">
              Resultados da Conversão
            </h1>
            <p className="text-slate-400 mt-1">
              ID: {conversion.id}
            </p>
          </div>
          <Button
            variant="primary"
            onClick={handleDownloadAll}
            disabled={results.length === 0}
          >
            <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
            Baixar Todos (ZIP)
          </Button>
        </div>
      </div>

      {/* Conversion Summary */}
      <div className="bg-slate-800 rounded-xl shadow-lg shadow-slate-900/50 p-6 mb-6 border border-slate-700">
        <h2 className="text-lg font-semibold text-slate-100 mb-4">
          Resumo da Conversão
        </h2>

        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mb-4">
          <div className="text-center">
            <p className="text-3xl font-bold text-blue-400">
              {conversion.total_files}
            </p>
            <p className="text-sm text-slate-400">Total de Arquivos</p>
          </div>
          <div className="text-center">
            <p className="text-3xl font-bold text-green-400">
              {conversion.successful_files}
            </p>
            <p className="text-sm text-slate-400">Convertidos</p>
          </div>
          <div className="text-center">
            <p className="text-3xl font-bold text-red-400">
              {conversion.failed_files}
            </p>
            <p className="text-sm text-slate-400">Falhas</p>
          </div>
          <div className="text-center">
            <p className="text-3xl font-bold text-blue-400">
              {Math.round(conversion.progress * 100)}%
            </p>
            <p className="text-sm text-slate-400">Progresso</p>
          </div>
        </div>

        <ProgressBar progress={conversion.progress * 100} size="lg" />

        <div className="mt-4 flex items-center justify-between text-sm text-slate-400">
          <span>
            Status: <span className={`font-medium ${
              conversion.status === ConversionStatus.COMPLETED ? 'text-green-400' :
              conversion.status === ConversionStatus.FAILED ? 'text-red-400' :
              'text-blue-400'
            }`}>
              {apiUtils.getStatusText(conversion.status)}
            </span>
          </span>
          <span>
            Formato: {conversion.output_format}
          </span>
        </div>
      </div>

      {/* Results List */}
      <div className="bg-slate-800 rounded-xl shadow-lg shadow-slate-900/50 overflow-hidden border border-slate-700">
        <div className="px-6 py-4 border-b border-slate-700">
          <h2 className="text-lg font-semibold text-slate-100">
            Arquivos Convertidos ({results.length})
          </h2>
        </div>

        {results.length === 0 ? (
          <div className="p-12 text-center">
            <svg className="w-16 h-16 text-slate-600 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M5 19a2 2 0 01-2-2V7a2 2 0 012-2h4l2 2h4a2 2 0 012 2v1M5 19h14a2 2 0 002-2v-5a2 2 0 00-2-2H9a2 2 0 00-2 2v5a2 2 0 01-2 2z" />
            </svg>
            <p className="text-slate-400">Nenhum resultado encontrado</p>
          </div>
        ) : (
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
                      <span className="text-sm text-red-400">
                        Erro
                      </span>
                    ) : (
                      <span className="text-sm text-green-400">
                        Sucesso
                      </span>
                    )}

                    {/* Download button */}
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => handleDownloadResult(result.id)}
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
        )}
      </div>

      {/* Back button */}
      <div className="mt-6">
        <Button
          variant="secondary"
          onClick={() => navigate('/')}
        >
          <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 19l-7-7m0 0l7-7m-7 7h18" />
          </svg>
          Nova Conversão
        </Button>
      </div>
    </div>
  );
};

export default Results;
