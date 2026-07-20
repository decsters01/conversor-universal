/**
 * Home Page - Main conversion interface
 */

import React, { useState, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import FolderSelector from '../components/features/FolderSelector';
import FileSelector from '../components/features/FileSelector';
import OutputFormatSelector from '../components/features/OutputFormatSelector';
import OutputFolderSelector from '../components/features/OutputFolderSelector';
import ConversionProgress from '../components/features/ConversionProgress';
import Button from '../components/common/Button';
import { conversionApi } from '../services/api';
import {
  ConversionCreate,
  ConversionDetail,
  FileType,
  FolderValidation,
  OutputFormat,
  ConversionStatus,
} from '../types';

/**
 * Home page component
 */
const Home: React.FC = () => {
  const navigate = useNavigate();

  // State
  const [inputType, setInputType] = useState<'folder' | 'files'>('folder');
  const [folderPath, setFolderPath] = useState<string>('');
  const [selectedFiles, setSelectedFiles] = useState<string[]>([]);
  const [outputFormat, setOutputFormat] = useState<OutputFormat>(OutputFormat.FULL_TEXT);
  const [outputDirectory, setOutputDirectory] = useState<string>('');
  const [folderValidation, setFolderValidation] = useState<FolderValidation | null>(null);
  const [conversion, setConversion] = useState<ConversionDetail | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Handle folder selection
  const handleFolderSelect = useCallback((path: string, validation: FolderValidation) => {
    setFolderPath(path);
    setFolderValidation(validation);
    setError(null);
  }, []);

  // Handle file selection
  const handleFilesSelect = useCallback((files: string[]) => {
    setSelectedFiles(files);
    setError(null);
  }, []);

  // Handle output format change
  const handleOutputFormatChange = useCallback((format: OutputFormat) => {
    setOutputFormat(format);
  }, []);

  // Handle output directory selection
  const handleOutputDirectoryChange = useCallback((directory: string) => {
    setOutputDirectory(directory);
  }, []);

  // Validate form
  const isFormValid = () => {
    if (inputType === 'folder') {
      return folderPath && folderValidation?.valid && outputDirectory;
    } else {
      return selectedFiles.length > 0 && outputDirectory;
    }
  };

  // Start conversion
  const handleStartConversion = async () => {
    if (!isFormValid()) {
      setError('Por favor, preencha todos os campos obrigatórios.');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const conversionData: ConversionCreate = {
        input_type: inputType,
        folder_path: inputType === 'folder' ? folderPath : undefined,
        selected_files: inputType === 'files' ? selectedFiles : undefined,
        output_format: outputFormat,
        output_directory: outputDirectory,
      };

      const result = await conversionApi.createConversion(conversionData);

      // Fetch full conversion details
      const conversionDetail = await conversionApi.getConversion(result.id);
      setConversion(conversionDetail);

    } catch (err: any) {
      setError(err.message || 'Erro ao iniciar conversão.');
    } finally {
      setLoading(false);
    }
  };

  // Handle conversion completion
  const handleConversionComplete = useCallback(() => {
    if (conversion) {
      navigate(`/results/${conversion.id}`);
    }
  }, [conversion, navigate]);

  // Detect file type from selection
  const detectFileType = (): FileType | undefined => {
    const videoExts = ['.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv', '.webm', '.m4v'];
    const audioExts = ['.mp3', '.wav', '.flac', '.aac', '.ogg', '.m4a'];
    const imageExts = ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.tiff'];
    const pdfExts = ['.pdf'];

    if (inputType === 'files' && selectedFiles.length > 0) {
      const ext = selectedFiles[0].toLowerCase().substring(selectedFiles[0].lastIndexOf('.'));
      if (videoExts.includes(ext)) return FileType.VIDEO;
      if (audioExts.includes(ext)) return FileType.AUDIO;
      if (imageExts.includes(ext)) return FileType.IMAGE;
      if (pdfExts.includes(ext)) return FileType.PDF;
      return undefined;
    }

    return undefined;
  };

  // Reset form
  const handleReset = () => {
    setFolderPath('');
    setSelectedFiles([]);
    setFolderValidation(null);
    setConversion(null);
    setError(null);
  };

  return (
    <div className="max-w-4xl mx-auto">
      {/* Header */}
      <div className="text-center mb-8">
        <h1 className="text-3xl font-bold text-slate-50 mb-2">
          Conversor Universal
        </h1>
        <p className="text-slate-400">
          Converta seus arquivos de vídeo, áudio, imagem e PDF para texto
        </p>
      </div>

      {/* Error Message */}
      {error && (
        <div className="mb-6 p-4 bg-red-900/30 border border-red-700 rounded-lg">
          <div className="flex items-center">
            <svg className="w-5 h-5 text-red-400 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            <p className="text-red-300">{error}</p>
          </div>
        </div>
      )}

      {/* Conversion Progress */}
      {conversion && (
        <div className="mb-8">
          <ConversionProgress
            conversion={conversion}
            onComplete={handleConversionComplete}
            onCancel={() => setConversion(null)}
          />
        </div>
      )}

      {/* Main Form */}
      {!conversion && (
        <div className="bg-slate-800 rounded-xl shadow-lg shadow-slate-900/50 p-6 space-y-6 border border-slate-700">
          {/* Input Type Selection */}
          <div>
            <label className="block text-sm font-medium text-slate-300 mb-3">
              Tipo de Entrada
            </label>
            <div className="flex space-x-4">
              <button
                onClick={() => setInputType('folder')}
                className={`flex-1 p-4 border-2 rounded-lg transition-colors ${
                  inputType === 'folder'
                    ? 'border-blue-500 bg-blue-600/10'
                    : 'border-slate-600 hover:border-slate-500 bg-slate-700/50'
                }`}
              >
                <div className="text-center">
                  <svg className="w-8 h-8 mx-auto mb-2 text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 7v10a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-6l-2-2H5a2 2 0 00-2 2z" />
                  </svg>
                  <span className="font-medium text-slate-200">Pasta</span>
                  <p className="text-xs text-slate-400 mt-1">Selecionar Pasta (com subpastas)</p>
                </div>
              </button>

              <button
                onClick={() => setInputType('files')}
                className={`flex-1 p-4 border-2 rounded-lg transition-colors ${
                  inputType === 'files'
                    ? 'border-blue-500 bg-blue-600/10'
                    : 'border-slate-600 hover:border-slate-500 bg-slate-700/50'
                }`}
              >
                <div className="text-center">
                  <svg className="w-8 h-8 mx-auto mb-2 text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                  </svg>
                  <span className="font-medium text-slate-200">Arquivos</span>
                  <p className="text-xs text-slate-400 mt-1">Selecionar arquivos</p>
                </div>
              </button>
            </div>
          </div>

          {/* Input Selection */}
          {inputType === 'folder' ? (
            <FolderSelector
              onFolderSelect={handleFolderSelect}
              disabled={loading}
            />
          ) : (
            <FileSelector
              onFilesSelect={handleFilesSelect}
              disabled={loading}
            />
          )}

          {/* Output Format */}
          <OutputFormatSelector
            value={outputFormat}
            onChange={handleOutputFormatChange}
            disabled={loading}
            fileType={detectFileType()}
          />

          {/* Output Directory */}
          <OutputFolderSelector
            onDirectoryChange={handleOutputDirectoryChange}
            disabled={loading}
          />

          {/* Action Buttons */}
          <div className="flex space-x-4 pt-4">
            <Button
              variant="primary"
              size="lg"
              fullWidth
              loading={loading}
              disabled={!isFormValid()}
              onClick={handleStartConversion}
            >
              Iniciar Conversão
            </Button>

            <Button
              variant="secondary"
              size="lg"
              onClick={handleReset}
              disabled={loading}
            >
              Limpar
            </Button>
          </div>
        </div>
      )}
    </div>
  );
};

export default Home;
