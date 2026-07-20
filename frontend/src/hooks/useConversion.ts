/**
 * useConversion Hook - Manage conversion state
 */

import { useState, useCallback, useEffect } from 'react';
import { conversionApi } from '../services/api';
import {
  Conversion,
  ConversionCreate,
  ConversionDetail,
  ConversionStatus,
  UseConversionReturn,
} from '../types';

/**
 * Hook for managing conversion operations
 */
export const useConversion = (conversionId?: string): UseConversionReturn => {
  const [conversion, setConversion] = useState<ConversionDetail | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Fetch conversion if ID is provided
  useEffect(() => {
    if (!conversionId) return;

    const fetchConversion = async () => {
      try {
        setLoading(true);
        const data = await conversionApi.getConversion(conversionId);
        setConversion(data);
      } catch (err: any) {
        setError(err.message || 'Failed to fetch conversion');
      } finally {
        setLoading(false);
      }
    };

    fetchConversion();
  }, [conversionId]);

  // Create new conversion
  const createConversion = useCallback(async (data: ConversionCreate) => {
    try {
      setLoading(true);
      setError(null);

      const result = await conversionApi.createConversion(data);
      const detail = await conversionApi.getConversion(result.id);
      setConversion(detail);

      return detail;
    } catch (err: any) {
      setError(err.message || 'Failed to create conversion');
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  // Cancel conversion
  const cancelConversion = useCallback(async () => {
    if (!conversion) return;

    try {
      setLoading(true);
      await conversionApi.cancelConversion(conversion.id);

      setConversion(prev => prev ? {
        ...prev,
        status: ConversionStatus.CANCELLED,
      } : null);
    } catch (err: any) {
      setError(err.message || 'Failed to cancel conversion');
    } finally {
      setLoading(false);
    }
  }, [conversion]);

  // Pause conversion
  const pauseConversion = useCallback(async () => {
    if (!conversion) return;

    try {
      setLoading(true);
      await conversionApi.pauseConversion(conversion.id);

      setConversion(prev => prev ? {
        ...prev,
        status: ConversionStatus.PAUSED,
      } : null);
    } catch (err: any) {
      setError(err.message || 'Failed to pause conversion');
    } finally {
      setLoading(false);
    }
  }, [conversion]);

  // Resume conversion
  const resumeConversion = useCallback(async () => {
    if (!conversion) return;

    try {
      setLoading(true);
      await conversionApi.resumeConversion(conversion.id);

      setConversion(prev => prev ? {
        ...prev,
        status: ConversionStatus.RUNNING,
      } : null);
    } catch (err: any) {
      setError(err.message || 'Failed to resume conversion');
    } finally {
      setLoading(false);
    }
  }, [conversion]);

  return {
    conversion,
    loading,
    error,
    createConversion,
    cancelConversion,
    pauseConversion,
    resumeConversion,
  };
};

export default useConversion;
