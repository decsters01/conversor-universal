/**
 * Custom test utilities for Conversor Universal
 */

import React, { ReactElement } from 'react';
import { render, RenderOptions } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { BrowserRouter } from 'react-router-dom';

// Custom render with providers
interface CustomRenderOptions extends Omit<RenderOptions, 'wrapper'> {
  initialEntries?: string[];
}

/**
 * Render component with all providers
 */
function renderWithProviders(
  ui: ReactElement,
  {
    initialEntries = ['/'],
    ...renderOptions
  }: CustomRenderOptions = {}
) {
  function Wrapper({ children }: { children: React.ReactNode }) {
    return (
      <BrowserRouter>
        {children}
      </BrowserRouter>
    );
  }

  return {
    user: userEvent.setup(),
    ...render(ui, { wrapper: Wrapper, ...renderOptions }),
  };
}

// Mock API responses
export const mockApiResponse = {
  success: <T,>(data: T) => ({
    data,
    status: 200,
    statusText: 'OK',
    headers: {},
    config: {},
  }),
  error: (message: string, status: number = 400) => ({
    response: {
      data: { detail: message },
      status,
      statusText: 'Error',
      headers: {},
      config: {},
    },
  }),
};

// Mock conversion data
export const mockConversion = {
  id: '123e4567-e89b-12d3-a456-426614174000',
  input_type: 'folder',
  folder_path: '/path/to/input',
  output_format: 'full_text',
  output_directory: '/path/to/output',
  status: 'pending' as const,
  progress: 0,
  total_files: 5,
  processed_files: 0,
  successful_files: 0,
  failed_files: 0,
  created_at: new Date().toISOString(),
};

export const mockConversionRunning = {
  ...mockConversion,
  status: 'running' as const,
  progress: 0.5,
  processed_files: 3,
  successful_files: 2,
  failed_files: 1,
};

export const mockConversionCompleted = {
  ...mockConversion,
  status: 'completed' as const,
  progress: 1,
  processed_files: 5,
  successful_files: 5,
  failed_files: 0,
  completed_at: new Date().toISOString(),
};

// Mock file data
export const mockFile = {
  id: '123e4567-e89b-12d3-a456-426614174001',
  name: 'video.mp4',
  path: '/path/to/video.mp4',
  file_type: 'video' as const,
  extension: '.mp4',
  size: 1024 * 1024,
  status: 'pending' as const,
  metadata: {
    duration: 120.5,
    width: 1920,
    height: 1080,
  },
  created_at: new Date().toISOString(),
  updated_at: new Date().toISOString(),
};

// Mock result data
export const mockResult = {
  id: '123e4567-e89b-12d3-a456-426614174002',
  conversion_id: mockConversion.id,
  file_id: mockFile.id,
  original_filename: 'video.mp4',
  output_filename: 'video.txt',
  file_type: 'video' as const,
  output_format: 'text',
  processing_time: 45.5,
  created_at: new Date().toISOString(),
};

// Mock folder validation
export const mockFolderValidation = {
  valid: true,
  total_files: 10,
  supported_files: 8,
  files_by_type: {
    video: 3,
    audio: 2,
    image: 2,
    pdf: 1,
  },
  errors: [],
};

// Helper to wait for async operations
export const waitForAsync = () => new Promise(resolve => setTimeout(resolve, 0));

// Helper to create mock file
export const createMockFile = (
  name: string,
  content: string = 'test content',
  type: string = 'text/plain'
): File => {
  const blob = new Blob([content], { type });
  return new File([blob], name, { type });
};

// Re-export everything from testing library
export * from '@testing-library/react';
export { renderWithProviders as render };
