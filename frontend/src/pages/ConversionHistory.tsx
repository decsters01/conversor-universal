/**
 * ConversionHistory Page - Display conversion history
 */

import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { conversionApi, apiUtils } from '../services/api';
import { Conversion, ConversionListResponse, ConversionStatus } from '../types';
import Button from '../components/common/Button';
import ProgressBar from '../components/common/ProgressBar';

/**
 * ConversionHistory page component
 */
const ConversionHistory: React.FC = () => {
  const navigate = useNavigate();

  const [conversions, setConversions] = useState<Conversion[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(0);
  const pageSize = 10;

  // Fetch conversions
  useEffect(() => {
    const fetchConversions = async () => {
      try {
        setLoading(true);
        const data = await conversionApi.listConversions(pageSize, page * pageSize);
        setConversions(data.conversions);
        setTotal(data.total);
      } catch (err: any) {
        setError(err.message || 'Erro ao carregar histórico.');
      } finally {
        setLoading(false);
      }
    };

    fetchConversions();
  }, [page]);

  // Navigate to results
  const handleViewResults = (conversionId: string) => {
    navigate(`/results/${conversionId}`);
  };

  // Get status badge
  const getStatusBadge = (status: ConversionStatus) => {
    const statusConfig: Record<string, { label: string; class: string }> = {
      pending: { label: 'Pendente', class: 'bg-slate-700 text-slate-300' },
      running: { label: 'Em execução', class: 'bg-blue-900/50 text-blue-300' },
      paused: { label: 'Pausado', class: 'bg-yellow-900/50 text-yellow-300' },
      completed: { label: 'Concluído', class: 'bg-green-900/50 text-green-300' },
      failed: { label: 'Falhou', class: 'bg-red-900/50 text-red-300' },
      cancelled: { label: 'Cancelado', class: 'bg-orange-900/50 text-orange-300' },
    };

    const config = statusConfig[status] || statusConfig.pending;

    return (
      <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${config.class}`}>
        {config.label}
      </span>
    );
  };

  // Format date
  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('pt-BR', {
      day: '2-digit',
      month: '2-digit',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  // Calculate pagination
  const totalPages = Math.ceil(total / pageSize);

  if (loading && conversions.length === 0) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto mb-4"></div>
          <p className="text-slate-400">Carregando histórico...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-slate-50">
          Histórico de Conversões
        </h1>
        <p className="text-slate-400 mt-1">
          {total} conversões encontradas
        </p>
      </div>

      {/* Error Message */}
      {error && (
        <div className="mb-6 p-4 bg-red-900/30 border border-red-700 rounded-lg">
          <p className="text-red-300">{error}</p>
        </div>
      )}

      {/* Conversions List */}
      {conversions.length === 0 ? (
        <div className="bg-slate-800 rounded-xl shadow-lg shadow-slate-900/50 p-12 text-center border border-slate-700">
          <svg className="w-16 h-16 text-slate-600 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <h3 className="text-lg font-medium text-slate-200 mb-2">
            Nenhuma conversão encontrada
          </h3>
          <p className="text-slate-400 mb-6">
            Comece uma nova conversão para ver o histórico aqui.
          </p>
          <Button
            variant="primary"
            onClick={() => navigate('/')}
          >
            Nova Conversão
          </Button>
        </div>
      ) : (
        <div className="bg-slate-800 rounded-xl shadow-lg shadow-slate-900/50 overflow-hidden border border-slate-700">
          <ul className="divide-y divide-slate-700">
            {conversions.map((conversion) => (
              <li
                key={conversion.id}
                className="px-6 py-4 hover:bg-slate-700/50 cursor-pointer transition-colors"
                onClick={() => handleViewResults(conversion.id)}
              >
                <div className="flex items-center justify-between">
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center space-x-3 mb-2">
                      <h3 className="text-sm font-medium text-slate-100 truncate">
                        {conversion.folder_path || 'Arquivos selecionados'}
                      </h3>
                      {getStatusBadge(conversion.status)}
                    </div>

                    <div className="flex items-center space-x-6 text-sm text-slate-400">
                      <span>
                        <svg className="w-4 h-4 inline mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z" />
                        </svg>
                        {conversion.total_files} arquivos
                      </span>
                      <span>
                        <svg className="w-4 h-4 inline mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                        </svg>
                        {conversion.output_format}
                      </span>
                      <span>
                        <svg className="w-4 h-4 inline mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                        </svg>
                        {formatDate(conversion.created_at)}
                      </span>
                    </div>

                    {/* Progress bar for running conversions */}
                    {(conversion.status === ConversionStatus.RUNNING || 
                      conversion.status === ConversionStatus.PAUSED) && (
                      <div className="mt-3">
                        <ProgressBar
                          progress={conversion.progress * 100}
                          size="sm"
                          animated={conversion.status === ConversionStatus.RUNNING}
                        />
                      </div>
                    )}
                  </div>

                  <div className="ml-4 flex-shrink-0">
                    <svg className="w-5 h-5 text-slate-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                    </svg>
                  </div>
                </div>
              </li>
            ))}
          </ul>

          {/* Pagination */}
          {totalPages > 1 && (
            <div className="px-6 py-4 border-t border-slate-700 flex items-center justify-between">
              <p className="text-sm text-slate-400">
                Mostrando {page * pageSize + 1} a {Math.min((page + 1) * pageSize, total)} de {total} conversões
              </p>
              <div className="flex space-x-2">
                <Button
                  variant="secondary"
                  size="sm"
                  onClick={() => setPage(p => Math.max(0, p - 1))}
                  disabled={page === 0}
                >
                  Anterior
                </Button>
                <Button
                  variant="secondary"
                  size="sm"
                  onClick={() => setPage(p => Math.min(totalPages - 1, p + 1))}
                  disabled={page >= totalPages - 1}
                >
                  Próximo
                </Button>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default ConversionHistory;
