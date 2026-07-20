/**
 * ConversionProgress Component - Display conversion progress with ETA
 */

import React, { useEffect, useState, useCallback } from 'react';
import { ConversionDetail, ConversionStatus, ConversionProgressProps } from '../../types';
import { conversionApi, apiUtils } from '../../services/api';
import { getWebSocket, wsUtils } from '../../services/websocket';
import ProgressBar from '../common/ProgressBar';
import Button from '../common/Button';

const formatDuration = (totalSeconds: number): string => {
  const seconds = Math.max(0, Math.floor(totalSeconds));
  const hours = Math.floor(seconds / 3600);
  const minutes = Math.floor((seconds % 3600) / 60);
  const secs = seconds % 60;

  if (hours > 0) {
    return `${hours}h ${minutes}m ${secs}s`;
  }
  if (minutes > 0) {
    return `${minutes}m ${secs}s`;
  }
  return `${secs}s`;
};

/**
 * ConversionProgress component
 */
const ConversionProgress: React.FC<ConversionProgressProps> = ({
  conversion: initialConversion,
  onComplete,
  onCancel,
}) => {
  const [conversion, setConversion] = useState<ConversionDetail>(initialConversion);
  const [nowMs, setNowMs] = useState(() => Date.now());

  // Keep a ticking clock for live ETA / elapsed while running
  useEffect(() => {
    if (
      conversion.status !== ConversionStatus.RUNNING &&
      conversion.status !== ConversionStatus.PAUSED
    ) {
      return undefined;
    }

    const timer = setInterval(() => setNowMs(Date.now()), 1000);
    return () => clearInterval(timer);
  }, [conversion.status]);

  // WebSocket for real-time hints (progress/status)
  useEffect(() => {
    const ws = getWebSocket();

    const unsubscribe = ws.onMessage((message) => {
      if (message.conversion_id !== conversion.id) {
        return;
      }

      if (message.progress !== undefined) {
        setConversion((prev) => ({
          ...prev,
          progress: message.progress!,
        }));
      }

      if (message.status) {
        setConversion((prev) => ({
          ...prev,
          status: message.status as ConversionStatus,
        }));
      }

      if (wsUtils.isComplete(message)) {
        conversionApi.getConversion(conversion.id).then((updated) => {
          setConversion(updated);
          onComplete?.();
        });
      }
    });

    ws.connect(conversion.id);

    return () => {
      unsubscribe();
      ws.disconnect();
    };
  }, [conversion.id, onComplete]);

  // Always poll while active so ETA and counters stay fresh
  useEffect(() => {
    const isActive =
      conversion.status === ConversionStatus.RUNNING ||
      conversion.status === ConversionStatus.PAUSED ||
      conversion.status === ConversionStatus.PENDING;

    if (!isActive) {
      return undefined;
    }

    const interval = setInterval(async () => {
      try {
        const updated = await conversionApi.getConversion(conversion.id);
        setConversion(updated);

        if (
          updated.status === ConversionStatus.COMPLETED ||
          updated.status === ConversionStatus.FAILED ||
          updated.status === ConversionStatus.CANCELLED
        ) {
          if (updated.status === ConversionStatus.COMPLETED) {
            onComplete?.();
          }
          clearInterval(interval);
        }
      } catch (error) {
        console.error('Failed to fetch conversion status:', error);
      }
    }, 1500);

    return () => clearInterval(interval);
  }, [conversion.id, conversion.status, onComplete]);

  const handleCancel = useCallback(async () => {
    try {
      await conversionApi.cancelConversion(conversion.id);
      onCancel?.();
    } catch (error) {
      console.error('Failed to cancel conversion:', error);
    }
  }, [conversion.id, onCancel]);

  const handlePause = useCallback(async () => {
    try {
      await conversionApi.pauseConversion(conversion.id);
      setConversion((prev) => ({
        ...prev,
        status: ConversionStatus.PAUSED,
      }));
    } catch (error) {
      console.error('Failed to pause conversion:', error);
    }
  }, [conversion.id]);

  const handleResume = useCallback(async () => {
    try {
      await conversionApi.resumeConversion(conversion.id);
      setConversion((prev) => ({
        ...prev,
        status: ConversionStatus.RUNNING,
      }));
    } catch (error) {
      console.error('Failed to resume conversion:', error);
    }
  }, [conversion.id]);

  const getStatusDisplay = () => {
    const statusConfig: Record<string, { label: string; color: string }> = {
      pending: { label: 'Pendente', color: 'text-slate-400' },
      running: { label: 'Em execução', color: 'text-blue-400' },
      paused: { label: 'Pausado', color: 'text-yellow-400' },
      completed: { label: 'Concluído', color: 'text-green-400' },
      failed: { label: 'Falhou', color: 'text-red-400' },
      cancelled: { label: 'Cancelado', color: 'text-orange-400' },
    };

    return statusConfig[conversion.status] || statusConfig.pending;
  };

  const computeClientEtaSeconds = (): number | null => {
    if (
      conversion.status !== ConversionStatus.RUNNING &&
      conversion.status !== ConversionStatus.PAUSED
    ) {
      return null;
    }

    if (conversion.processed_files <= 0 || conversion.total_files <= 0) {
      return null;
    }

    const remaining = conversion.total_files - conversion.processed_files;
    if (remaining <= 0) {
      return 0;
    }

    const startedAt = conversion.started_at
      ? new Date(conversion.started_at).getTime()
      : null;
    if (!startedAt || Number.isNaN(startedAt)) {
      return null;
    }

    const elapsedSec = Math.max(0, (nowMs - startedAt) / 1000);
    if (elapsedSec <= 0) {
      return null;
    }

    const avg = elapsedSec / conversion.processed_files;
    return Math.max(0, Math.round(avg * remaining));
  };

  const getEstimatedTimeLabel = (): string | null => {
    if (
      conversion.status === ConversionStatus.COMPLETED ||
      conversion.status === ConversionStatus.FAILED ||
      conversion.status === ConversionStatus.CANCELLED
    ) {
      return null;
    }

    const etaSeconds =
      conversion.estimated_time_remaining ?? computeClientEtaSeconds();

    if (etaSeconds === null) {
      return 'Calculando estimativa…';
    }

    if (etaSeconds === 0 && conversion.processed_files >= conversion.total_files) {
      return 'Quase concluído…';
    }

    return `${formatDuration(etaSeconds)} restantes`;
  };

  const getElapsedLabel = (): string | null => {
    if (!conversion.started_at) {
      return null;
    }

    const startedAt = new Date(conversion.started_at).getTime();
    if (Number.isNaN(startedAt)) {
      return null;
    }

    const endMs =
      conversion.completed_at != null
        ? new Date(conversion.completed_at).getTime()
        : nowMs;

    return `Decorrido: ${formatDuration(Math.max(0, (endMs - startedAt) / 1000))}`;
  };

  const statusDisplay = getStatusDisplay();
  const etaLabel = getEstimatedTimeLabel();
  const elapsedLabel = getElapsedLabel();

  return (
    <div className="bg-slate-800 rounded-xl shadow-lg shadow-slate-900/50 p-6 border border-slate-700">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 className="text-lg font-semibold text-slate-100">
            Conversão em Andamento
          </h3>
          <p className="text-sm text-slate-400">
            ID: {conversion.id}
          </p>
        </div>
        <div className={`flex items-center space-x-2 ${statusDisplay.color}`}>
          <div className={`w-3 h-3 rounded-full ${
            conversion.status === ConversionStatus.RUNNING ? 'bg-blue-500 animate-pulse' :
            conversion.status === ConversionStatus.COMPLETED ? 'bg-green-500' :
            conversion.status === ConversionStatus.FAILED ? 'bg-red-500' : 'bg-slate-500'
          }`} />
          <span className="font-medium">{statusDisplay.label}</span>
        </div>
      </div>

      <div className="mb-6">
        <div className="flex justify-between items-center mb-2">
          <span className="text-sm font-medium text-slate-300">Progresso</span>
          <span className="text-sm font-medium text-slate-300">
            {apiUtils.formatProgress(conversion.progress)}
          </span>
        </div>
        <ProgressBar
          progress={conversion.progress * 100}
          size="lg"
          animated={conversion.status === ConversionStatus.RUNNING}
        />
      </div>

      {(etaLabel || elapsedLabel) && (
        <div className="mb-6 flex flex-wrap items-center justify-center gap-x-6 gap-y-2 text-sm text-slate-300">
          {etaLabel && (
            <p className="flex items-center">
              <svg className="w-4 h-4 mr-1.5 text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              {etaLabel}
            </p>
          )}
          {elapsedLabel && (
            <p className="text-slate-400">{elapsedLabel}</p>
          )}
        </div>
      )}

      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mb-6">
        <div className="bg-slate-700/50 rounded-lg p-3 text-center border border-slate-600">
          <p className="text-2xl font-bold text-slate-100">
            {conversion.total_files}
          </p>
          <p className="text-xs text-slate-400">Total</p>
        </div>
        <div className="bg-blue-900/30 rounded-lg p-3 text-center border border-blue-800">
          <p className="text-2xl font-bold text-blue-400">
            {conversion.processed_files}
          </p>
          <p className="text-xs text-slate-400">Processados</p>
        </div>
        <div className="bg-green-900/30 rounded-lg p-3 text-center border border-green-800">
          <p className="text-2xl font-bold text-green-400">
            {conversion.successful_files}
          </p>
          <p className="text-xs text-slate-400">Sucesso</p>
        </div>
        <div className="bg-red-900/30 rounded-lg p-3 text-center border border-red-800">
          <p className="text-2xl font-bold text-red-400">
            {conversion.failed_files}
          </p>
          <p className="text-xs text-slate-400">Falhas</p>
        </div>
      </div>

      {conversion.status === ConversionStatus.RUNNING && (
        <div className="flex space-x-3">
          <Button
            variant="secondary"
            onClick={handlePause}
            className="flex-1"
          >
            <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 9v6m4-6v6m7-3a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            Pausar
          </Button>
          <Button
            variant="danger"
            onClick={handleCancel}
            className="flex-1"
          >
            <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
            Cancelar
          </Button>
        </div>
      )}

      {conversion.status === ConversionStatus.PAUSED && (
        <div className="flex space-x-3">
          <Button
            variant="primary"
            onClick={handleResume}
            className="flex-1"
          >
            <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M14.752 11.168l-3.197-2.132A1 1 0 0010 9.87v4.263a1 1 0 001.555.832l3.197-2.132a1 1 0 000-1.664z" />
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            Retomar
          </Button>
          <Button
            variant="danger"
            onClick={handleCancel}
            className="flex-1"
          >
            <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
            Cancelar
          </Button>
        </div>
      )}

      {conversion.errors && conversion.errors.length > 0 && (
        <div className="mt-4 p-3 bg-red-900/30 border border-red-700 rounded-lg">
          <p className="text-sm font-medium text-red-300 mb-2">Erros:</p>
          <ul className="text-xs text-red-400 space-y-1 max-h-40 overflow-y-auto">
            {conversion.errors.map((error, index) => (
              <li key={index}>• {error}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
};

export default ConversionProgress;
