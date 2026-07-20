/**
 * useProgress Hook - Manage WebSocket progress
 */

import { useState, useCallback, useEffect, useRef } from 'react';
import { getWebSocket, wsUtils } from '../services/websocket';
import { ConversionStatus, ProgressMessage, UseProgressReturn } from '../types';

/**
 * Hook for managing WebSocket progress updates
 */
export const useProgress = (): UseProgressReturn => {
  const [progress, setProgress] = useState(0);
  const [status, setStatus] = useState<ConversionStatus>(ConversionStatus.PENDING);
  const [currentFile, setCurrentFile] = useState<string | undefined>();
  const [error, setError] = useState<string | undefined>();
  const [conversionId, setConversionId] = useState<string | null>(null);

  const wsRef = useRef(getWebSocket());

  // Connect to WebSocket
  const connect = useCallback((id: string) => {
    setConversionId(id);
    setProgress(0);
    setStatus(ConversionStatus.RUNNING);
    setError(undefined);

    const ws = wsRef.current;

    // Set up message handler
    const unsubscribeMessage = ws.onMessage((message: ProgressMessage) => {
      if (message.conversion_id !== id) return;

      // Update progress
      if (message.progress !== undefined) {
        setProgress(message.progress);
      }

      // Update status
      if (message.status) {
        setStatus(message.status as ConversionStatus);
      }

      // Update current file
      if (message.file_name) {
        setCurrentFile(message.file_name);
      }

      // Handle errors
      if (message.type === 'error' || message.error) {
        setError(message.error || 'Erro desconhecido');
      }

      // Handle completion
      if (wsUtils.isComplete(message)) {
        setStatus(ConversionStatus.COMPLETED);
        setProgress(1);
      }
    });

    // Set up error handler
    const unsubscribeError = ws.onError(() => {
      setError('Erro de conexão WebSocket');
    });

    // Connect
    ws.connect(id);

    // Return cleanup function
    return () => {
      unsubscribeMessage();
      unsubscribeError();
    };
  }, []);

  // Disconnect from WebSocket
  const disconnect = useCallback(() => {
    const ws = wsRef.current;
    ws.disconnect();
    setConversionId(null);
    setProgress(0);
    setStatus(ConversionStatus.PENDING);
    setCurrentFile(undefined);
    setError(undefined);
  }, []);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      const ws = wsRef.current;
      ws.disconnect();
    };
  }, []);

  // Send commands via WebSocket
  const cancel = useCallback(() => {
    if (conversionId) {
      wsRef.current.cancel();
    }
  }, [conversionId]);

  const pause = useCallback(() => {
    if (conversionId) {
      wsRef.current.pause();
    }
  }, [conversionId]);

  const resume = useCallback(() => {
    if (conversionId) {
      wsRef.current.resume();
    }
  }, [conversionId]);

  return {
    progress,
    status,
    currentFile,
    error,
    connect,
    disconnect,
  };
};

export default useProgress;
