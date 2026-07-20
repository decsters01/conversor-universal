/**
 * API Client for Conversor Universal Backend
 */

import axios, { AxiosInstance, AxiosResponse } from 'axios';
import {
  ApiResponse,
  Conversion,
  ConversionCreate,
  ConversionDetail,
  ConversionListResponse,
  ConversionResult,
  FolderValidation,
  ResultDetail,
  ResultListResponse,
  SupportedFormats,
} from '../types';
import { selectFilesNative, selectFolderNative } from './desktop';

// API Configuration
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';
const API_TIMEOUT = 30000; // 30 seconds

// Create Axios instance
const apiClient: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  timeout: API_TIMEOUT,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Response interceptor for error handling
apiClient.interceptors.response.use(
  (response: AxiosResponse) => response,
  (error) => {
    if (error.response) {
      const data = error.response.data;
      let message = 'Erro no servidor';

      // Handle different error formats
      if (typeof data === 'string') {
        message = data;
      } else if (data?.detail) {
        // FastAPI validation errors (array of objects)
        if (Array.isArray(data.detail)) {
          message = data.detail.map((err: any) => {
            if (typeof err === 'string') return err;
            if (err.msg) return `${err.loc?.join('.')}: ${err.msg}`;
            return JSON.stringify(err);
          }).join('; ');
        } else if (typeof data.detail === 'string') {
          message = data.detail;
        } else {
          message = JSON.stringify(data.detail);
        }
      } else if (data?.message) {
        message = typeof data.message === 'string' ? data.message : JSON.stringify(data.message);
      }

      throw new Error(message);
    } else if (error.request) {
      throw new Error('Sem resposta do servidor. Verifique sua conexão.');
    } else {
      throw new Error(error.message || 'Erro na requisição');
    }
  }
);

/**
 * Format API
 */
export const formatApi = {
  /**
   * Get supported file formats
   */
  getSupportedFormats: async (): Promise<SupportedFormats> => {
    const response = await apiClient.get<SupportedFormats>('/formats');
    return response.data;
  },
};

/**
 * Folder API
 */
export const folderApi = {
  /**
   * Open native OS folder picker (local backend)
   */
  browseFolder: async (
    title: string = 'Selecionar Pasta'
  ): Promise<{ cancelled: boolean; path: string | null }> => {
    // Prefer Electron native dialog (IPC) when running inside the desktop shell
    const electronPath = await selectFolderNative(title);
    if (electronPath !== undefined) {
      return {
        cancelled: electronPath === null,
        path: electronPath,
      };
    }

    // Fallback: backend tkinter dialog (web/dev without Electron)
    const response = await apiClient.post<{ cancelled: boolean; path: string | null }>(
      '/folders/browse',
      null,
      { params: { title }, timeout: 600000 }
    );
    return response.data;
  },

  /**
   * Validate a folder for conversion (recursive scan)
   */
  validateFolder: async (folderPath: string): Promise<FolderValidation> => {
    const response = await apiClient.post<FolderValidation>(
      '/folders/validate',
      null,
      { params: { folder_path: folderPath } }
    );
    return response.data;
  },

  /**
   * Open native OS multi-file picker and return absolute paths.
   * Required because the browser File API only exposes basenames.
   */
  browseFiles: async (
    title: string = 'Selecionar Arquivos'
  ): Promise<{ cancelled: boolean; paths: string[] }> => {
    const electronPaths = await selectFilesNative(title);
    if (electronPaths !== undefined) {
      return {
        cancelled: electronPaths.length === 0,
        paths: electronPaths,
      };
    }

    const response = await apiClient.post<{ cancelled: boolean; paths: string[] }>(
      '/files/browse',
      null,
      { params: { title }, timeout: 600000 }
    );
    return response.data;
  },
};

/**
 * Conversion API
 */
export const conversionApi = {
  /**
   * Create a new conversion
   */
  createConversion: async (data: ConversionCreate): Promise<Conversion> => {
    const response = await apiClient.post<Conversion>('/conversions', data);
    return response.data;
  },

  /**
   * List all conversions
   */
  listConversions: async (
    limit: number = 20,
    offset: number = 0,
    status?: string
  ): Promise<ConversionListResponse> => {
    const params: Record<string, any> = { limit, offset };
    if (status) params.status = status;

    const response = await apiClient.get<ConversionListResponse>('/conversions', { params });
    return response.data;
  },

  /**
   * Get conversion details
   */
  getConversion: async (conversionId: string): Promise<ConversionDetail> => {
    const response = await apiClient.get<ConversionDetail>(`/conversions/${conversionId}`);
    return response.data;
  },

  /**
   * Cancel a conversion
   */
  cancelConversion: async (conversionId: string): Promise<void> => {
    await apiClient.post(`/conversions/${conversionId}/cancel`);
  },

  /**
   * Pause a conversion
   */
  pauseConversion: async (conversionId: string): Promise<void> => {
    await apiClient.post(`/conversions/${conversionId}/pause`);
  },

  /**
   * Resume a conversion
   */
  resumeConversion: async (conversionId: string): Promise<void> => {
    await apiClient.post(`/conversions/${conversionId}/resume`);
  },

  /**
   * Get conversion results
   */
  getResults: async (
    conversionId: string,
    limit: number = 20,
    offset: number = 0
  ): Promise<ResultListResponse> => {
    const response = await apiClient.get<ResultListResponse>(
      `/conversions/${conversionId}/results`,
      { params: { limit, offset } }
    );
    return response.data;
  },

  /**
   * Get a specific result
   */
  getResult: async (resultId: string): Promise<ResultDetail> => {
    const response = await apiClient.get<ResultDetail>(`/results/${resultId}`);
    return response.data;
  },

  /**
   * Download a single result
   */
  downloadResult: async (resultId: string): Promise<Blob> => {
    const response = await apiClient.get(`/results/${resultId}/download`, {
      responseType: 'blob',
    });
    return response.data;
  },

  /**
   * Download all results as ZIP
   */
  downloadAllResults: async (conversionId: string): Promise<Blob> => {
    const response = await apiClient.get(`/conversions/${conversionId}/download`, {
      responseType: 'blob',
    });
    return response.data;
  },
};

/**
 * Utility functions
 */
export const apiUtils = {
  /**
   * Format file size in human-readable format
   */
  formatFileSize: (bytes: number): string => {
    if (bytes === 0) return '0 B';
    const units = ['B', 'KB', 'MB', 'GB', 'TB'];
    const unitIndex = Math.floor(Math.log(bytes) / Math.log(1024));
    const size = bytes / Math.pow(1024, unitIndex);
    return `${size.toFixed(1)} ${units[unitIndex]}`;
  },

  /**
   * Format duration in human-readable format
   */
  formatDuration: (seconds?: number): string => {
    if (!seconds || seconds < 0) return 'Unknown';
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = Math.floor(seconds % 60);

    const parts: string[] = [];
    if (hours > 0) parts.push(`${hours}h`);
    if (minutes > 0) parts.push(`${minutes}m`);
    if (secs > 0 || parts.length === 0) parts.push(`${secs}s`);

    return parts.join(' ');
  },

  /**
   * Format progress percentage
   */
  formatProgress: (progress: number): string => {
    return `${Math.round(progress * 100)}%`;
  },

  /**
   * Get status display text
   */
  getStatusText: (status: string): string => {
    const statusMap: Record<string, string> = {
      pending: 'Pending',
      running: 'Running',
      paused: 'Paused',
      completed: 'Completed',
      failed: 'Failed',
      cancelled: 'Cancelled',
      processing: 'Processing',
    };
    return statusMap[status] || status;
  },

  /**
   * Get status color class
   */
  getStatusColor: (status: string): string => {
    const colorMap: Record<string, string> = {
      pending: 'text-gray-500',
      running: 'text-blue-500',
      paused: 'text-yellow-500',
      completed: 'text-green-500',
      failed: 'text-red-500',
      cancelled: 'text-orange-500',
      processing: 'text-blue-500',
    };
    return colorMap[status] || 'text-gray-500';
  },
};

export default apiClient;
