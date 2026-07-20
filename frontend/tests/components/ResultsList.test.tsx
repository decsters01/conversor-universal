/**
 * Tests for ResultsList component
 */

import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import ResultsList from '../../src/components/features/ResultsList';
import { ConversionResult } from '../../src/types';

// Mock the API
jest.mock('../../src/services/api', () => ({
  conversionApi: {
    downloadResult: jest.fn(),
    downloadAllResults: jest.fn(),
  },
  apiUtils: {
    formatDuration: jest.fn((s) => `${s}s`),
  },
}));

describe('ResultsList', () => {
  const mockResults: ConversionResult[] = [
    {
      id: '1',
      conversion_id: 'conv-1',
      file_id: 'file-1',
      original_filename: 'video.mp4',
      output_filename: 'video.txt',
      file_type: 'video' as any,
      output_format: 'text',
      processing_time: 45.5,
      created_at: new Date().toISOString(),
    },
    {
      id: '2',
      conversion_id: 'conv-1',
      file_id: 'file-2',
      original_filename: 'audio.mp3',
      output_filename: 'audio.txt',
      file_type: 'audio' as any,
      output_format: 'text',
      processing_time: 30.2,
      created_at: new Date().toISOString(),
    },
    {
      id: '3',
      conversion_id: 'conv-1',
      file_id: 'file-3',
      original_filename: 'image.jpg',
      output_filename: 'image.txt',
      file_type: 'image' as any,
      output_format: 'text',
      error: 'OCR failed',
      created_at: new Date().toISOString(),
    },
  ];

  const defaultProps = {
    results: mockResults,
    onDownload: jest.fn(),
    onDownloadAll: jest.fn(),
  };

  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('renders results list', () => {
    render(<ResultsList {...defaultProps} />);

    expect(screen.getByText('video.mp4')).toBeInTheDocument();
    expect(screen.getByText('audio.mp3')).toBeInTheDocument();
    expect(screen.getByText('image.jpg')).toBeInTheDocument();
  });

  it('displays result count', () => {
    render(<ResultsList {...defaultProps} />);

    expect(screen.getByText(/Arquivos Convertidos \(3\)/)).toBeInTheDocument();
  });

  it('shows download button for each result', () => {
    render(<ResultsList {...defaultProps} />);

    const downloadButtons = screen.getAllByRole('button');
    // Should have download buttons for each result plus download all
    expect(downloadButtons.length).toBeGreaterThan(3);
  });

  it('calls onDownload when download button is clicked', async () => {
    const user = userEvent.setup();
    const onDownload = jest.fn();

    render(<ResultsList {...defaultProps} onDownload={onDownload} />);

    // Find and click the first download button
    const downloadButtons = screen.getAllByRole('button');
    await user.click(downloadButtons[0]);

    expect(onDownload).toHaveBeenCalled();
  });

  it('calls onDownloadAll when download all button is clicked', async () => {
    const user = userEvent.setup();
    const onDownloadAll = jest.fn();

    render(<ResultsList {...defaultProps} onDownloadAll={onDownloadAll} />);

    // Find and click the download all button
    const downloadAllButton = screen.getByText('Baixar Todos (ZIP)');
    await user.click(downloadAllButton);

    expect(onDownloadAll).toHaveBeenCalled();
  });

  it('shows processing time when available', () => {
    render(<ResultsList {...defaultProps} />);

    expect(screen.getByText('45.5s')).toBeInTheDocument();
    expect(screen.getByText('30.2s')).toBeInTheDocument();
  });

  it('shows success status for successful results', () => {
    render(<ResultsList {...defaultProps} />);

    const successTexts = screen.getAllByText('Sucesso');
    expect(successTexts.length).toBe(2);
  });

  it('shows error status for failed results', () => {
    render(<ResultsList {...defaultProps} />);

    expect(screen.getByText('Erro')).toBeInTheDocument();
  });

  it('shows error message for failed results', () => {
    render(<ResultsList {...defaultProps} />);

    expect(screen.getByText('OCR failed')).toBeInTheDocument();
  });

  it('disables download button for failed results', () => {
    render(<ResultsList {...defaultProps} />);

    // The download button for the failed result should be disabled
    const downloadButtons = screen.getAllByRole('button');
    // Find the button next to the error result
    const errorResult = screen.getByText('image.jpg').closest('li');
    const errorButton = errorResult?.querySelector('button');
    expect(errorButton).toBeDisabled();
  });

  it('shows empty state when no results', () => {
    render(<ResultsList {...defaultProps} results={[]} />);

    expect(screen.getByText('Nenhum resultado encontrado')).toBeInTheDocument();
  });

  it('disables download all when no results', () => {
    render(<ResultsList {...defaultProps} results={[]} />);

    const downloadAllButton = screen.getByText('Baixar Todos (ZIP)');
    expect(downloadAllButton).toBeDisabled();
  });
});
