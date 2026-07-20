/**
 * Tests for ConversionProgress component
 */

import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import ConversionProgress from '../../src/components/features/ConversionProgress';
import { ConversionDetail, ConversionStatus } from '../../src/types';

// Mock the API and WebSocket
jest.mock('../../src/services/api', () => ({
  conversionApi: {
    getConversion: jest.fn(),
    cancelConversion: jest.fn(),
    pauseConversion: jest.fn(),
    resumeConversion: jest.fn(),
  },
  apiUtils: {
    formatProgress: jest.fn((p) => `${Math.round(p * 100)}%`),
    formatDuration: jest.fn((s) => `${s}s`),
  },
}));

jest.mock('../../src/services/websocket', () => ({
  getWebSocket: jest.fn(() => ({
    connect: jest.fn(),
    disconnect: jest.fn(),
    onMessage: jest.fn(() => jest.fn()),
    onError: jest.fn(() => jest.fn()),
    cancel: jest.fn(),
    pause: jest.fn(),
    resume: jest.fn(),
  })),
  wsUtils: {
    isComplete: jest.fn(() => false),
  },
}));

describe('ConversionProgress', () => {
  const mockConversion: ConversionDetail = {
    id: '123e4567-e89b-12d3-a456-426614174000',
    input_type: 'folder',
    folder_path: '/path/to/input',
    output_format: 'full_text' as any,
    output_directory: '/path/to/output',
    status: ConversionStatus.RUNNING,
    progress: 0.5,
    total_files: 10,
    processed_files: 5,
    successful_files: 4,
    failed_files: 1,
    files: [],
    errors: [],
    created_at: new Date().toISOString(),
  };

  const defaultProps = {
    conversion: mockConversion,
    onComplete: jest.fn(),
    onCancel: jest.fn(),
  };

  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('renders conversion progress', () => {
    render(<ConversionProgress {...defaultProps} />);

    expect(screen.getByText('Conversão em Andamento')).toBeInTheDocument();
    expect(screen.getByText(/ID:/)).toBeInTheDocument();
  });

  it('displays progress percentage', () => {
    render(<ConversionProgress {...defaultProps} />);

    expect(screen.getByText('50%')).toBeInTheDocument();
  });

  it('displays file statistics', () => {
    render(<ConversionProgress {...defaultProps} />);

    expect(screen.getByText('10')).toBeInTheDocument(); // Total
    expect(screen.getByText('5')).toBeInTheDocument(); // Processed
    expect(screen.getByText('4')).toBeInTheDocument(); // Successful
    expect(screen.getByText('1')).toBeInTheDocument(); // Failed
  });

  it('shows running status', () => {
    render(<ConversionProgress {...defaultProps} />);

    expect(screen.getByText('Em execução')).toBeInTheDocument();
  });

  it('shows paused status', () => {
    const pausedConversion = {
      ...mockConversion,
      status: ConversionStatus.PAUSED,
    };

    render(<ConversionProgress {...defaultProps} conversion={pausedConversion} />);

    expect(screen.getByText('Pausado')).toBeInTheDocument();
  });

  it('shows completed status', () => {
    const completedConversion = {
      ...mockConversion,
      status: ConversionStatus.COMPLETED,
      progress: 1,
    };

    render(<ConversionProgress {...defaultProps} conversion={completedConversion} />);

    expect(screen.getByText('Concluído')).toBeInTheDocument();
  });

  it('shows pause button when running', () => {
    render(<ConversionProgress {...defaultProps} />);

    expect(screen.getByText('Pausar')).toBeInTheDocument();
    expect(screen.getByText('Cancelar')).toBeInTheDocument();
  });

  it('shows resume button when paused', () => {
    const pausedConversion = {
      ...mockConversion,
      status: ConversionStatus.PAUSED,
    };

    render(<ConversionProgress {...defaultProps} conversion={pausedConversion} />);

    expect(screen.getByText('Retomar')).toBeInTheDocument();
    expect(screen.getByText('Cancelar')).toBeInTheDocument();
  });

  it('does not show action buttons when completed', () => {
    const completedConversion = {
      ...mockConversion,
      status: ConversionStatus.COMPLETED,
      progress: 1,
    };

    render(<ConversionProgress {...defaultProps} conversion={completedConversion} />);

    expect(screen.queryByText('Pausar')).not.toBeInTheDocument();
    expect(screen.queryByText('Cancelar')).not.toBeInTheDocument();
  });

  it('displays errors when present', () => {
    const conversionWithErrors = {
      ...mockConversion,
      errors: ['Error processing video.mp4', 'Error processing audio.mp3'],
    };

    render(<ConversionProgress {...defaultProps} conversion={conversionWithErrors} />);

    expect(screen.getByText('Erros:')).toBeInTheDocument();
    expect(screen.getByText(/Error processing video.mp4/)).toBeInTheDocument();
    expect(screen.getByText(/Error processing audio.mp3/)).toBeInTheDocument();
  });
});
