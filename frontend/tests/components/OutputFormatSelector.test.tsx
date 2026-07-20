/**
 * Tests for OutputFormatSelector component
 */

import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import OutputFormatSelector from '../../src/components/features/OutputFormatSelector';
import { OutputFormat } from '../../src/types';

describe('OutputFormatSelector', () => {
  const defaultProps = {
    value: OutputFormat.FULL_TEXT,
    onChange: jest.fn(),
    disabled: false,
  };

  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('renders all format options', () => {
    render(<OutputFormatSelector {...defaultProps} />);

    expect(screen.getByText('Texto Completo')).toBeInTheDocument();
    expect(screen.getByText('Vídeo → Texto')).toBeInTheDocument();
    expect(screen.getByText('Áudio → Texto')).toBeInTheDocument();
    expect(screen.getByText('Imagem → Texto')).toBeInTheDocument();
    expect(screen.getByText('PDF → Texto')).toBeInTheDocument();
    expect(screen.getByText('Apenas Áudio')).toBeInTheDocument();
    expect(screen.getByText('Apenas OCR')).toBeInTheDocument();
  });

  it('highlights the selected format', () => {
    render(<OutputFormatSelector {...defaultProps} value={OutputFormat.AUDIO_ONLY} />);

    const audioOnlyButton = screen.getByText('Apenas Áudio').closest('button');
    expect(audioOnlyButton).toHaveClass('border-primary-500');
  });

  it('calls onChange when a format is selected', async () => {
    const user = userEvent.setup();
    const onChange = jest.fn();

    render(<OutputFormatSelector {...defaultProps} onChange={onChange} />);

    await user.click(screen.getByText('Áudio → Texto'));

    expect(onChange).toHaveBeenCalledWith(OutputFormat.AUDIO_TO_TEXT);
  });

  it('disables all buttons when disabled prop is true', () => {
    render(<OutputFormatSelector {...defaultProps} disabled={true} />);

    const buttons = screen.getAllByRole('button');
    buttons.forEach(button => {
      expect(button).toBeDisabled();
    });
  });

  it('shows description for each format', () => {
    render(<OutputFormatSelector {...defaultProps} />);

    expect(screen.getByText('Converte todos os arquivos para texto')).toBeInTheDocument();
    expect(screen.getByText('Extrai áudio do vídeo e transcreve para texto')).toBeInTheDocument();
    expect(screen.getByText('Transcreve áudio para texto em português')).toBeInTheDocument();
    expect(screen.getByText('Extrai texto de imagens usando OCR')).toBeInTheDocument();
    expect(screen.getByText('Extrai texto de documentos PDF')).toBeInTheDocument();
    expect(screen.getByText('Extrai apenas o áudio de vídeos')).toBeInTheDocument();
    expect(screen.getByText('Extrai apenas texto de imagens')).toBeInTheDocument();
  });

  it('shows selected format info', () => {
    render(<OutputFormatSelector {...defaultProps} value={OutputFormat.VIDEO_TO_TEXT} />);

    expect(screen.getByText(/Formato selecionado:/)).toBeInTheDocument();
    expect(screen.getByText(/Vídeo → Texto/)).toBeInTheDocument();
  });

  it('filters formats based on fileType for video', () => {
    render(<OutputFormatSelector {...defaultProps} fileType="video" />);

    // Should show video-compatible formats
    expect(screen.getByText('Texto Completo')).toBeInTheDocument();
    expect(screen.getByText('Vídeo → Texto')).toBeInTheDocument();
    expect(screen.getByText('Apenas Áudio')).toBeInTheDocument();

    // Should not show incompatible formats
    expect(screen.queryByText('Imagem → Texto')).not.toBeInTheDocument();
    expect(screen.queryByText('PDF → Texto')).not.toBeInTheDocument();
  });

  it('filters formats based on fileType for audio', () => {
    render(<OutputFormatSelector {...defaultProps} fileType="audio" />);

    expect(screen.getByText('Texto Completo')).toBeInTheDocument();
    expect(screen.getByText('Áudio → Texto')).toBeInTheDocument();

    expect(screen.queryByText('Vídeo → Texto')).not.toBeInTheDocument();
    expect(screen.queryByText('Apenas Áudio')).not.toBeInTheDocument();
  });

  it('filters formats based on fileType for image', () => {
    render(<OutputFormatSelector {...defaultProps} fileType="image" />);

    expect(screen.getByText('Texto Completo')).toBeInTheDocument();
    expect(screen.getByText('Imagem → Texto')).toBeInTheDocument();
    expect(screen.getByText('Apenas OCR')).toBeInTheDocument();

    expect(screen.queryByText('Vídeo → Texto')).not.toBeInTheDocument();
    expect(screen.queryByText('Áudio → Texto')).not.toBeInTheDocument();
  });

  it('filters formats based on fileType for pdf', () => {
    render(<OutputFormatSelector {...defaultProps} fileType="pdf" />);

    expect(screen.getByText('Texto Completo')).toBeInTheDocument();
    expect(screen.getByText('PDF → Texto')).toBeInTheDocument();

    expect(screen.queryByText('Vídeo → Texto')).not.toBeInTheDocument();
    expect(screen.queryByText('Áudio → Texto')).not.toBeInTheDocument();
    expect(screen.queryByText('Imagem → Texto')).not.toBeInTheDocument();
  });
});
