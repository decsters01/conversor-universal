/**
 * Type definitions for Conversor Universal Frontend
 */

// Enums
export enum FileType {
  VIDEO = 'video',
  AUDIO = 'audio',
  IMAGE = 'image',
  PDF = 'pdf',
  UNKNOWN = 'unknown',
}

export enum FileStatus {
  PENDING = 'pending',
  PROCESSING = 'processing',
  COMPLETED = 'completed',
  FAILED = 'failed',
}

export enum OutputFormat {
  FULL_TEXT = 'full_text',
  AUDIO_ONLY = 'audio_only',
  OCR_ONLY = 'ocr_only',
  PDF_TEXT = 'pdf_text',
  VIDEO_TO_TEXT = 'video_to_text',
  IMAGE_TO_TEXT = 'image_to_text',
  AUDIO_TO_TEXT = 'audio_to_text',
  VIDEO_TO_AUDIO = 'video_to_audio',
}

export enum ConversionStatus {
  PENDING = 'pending',
  RUNNING = 'running',
  PAUSED = 'paused',
  COMPLETED = 'completed',
  FAILED = 'failed',
  CANCELLED = 'cancelled',
}

// File Types
export interface FileMetadata {
  duration?: number;
  width?: number;
  height?: number;
  bitrate?: number;
  sample_rate?: number;
  channels?: number;
  page_count?: number;
}

export interface FileInfo {
  id: string;
  name: string;
  path: string;
  file_type: FileType;
  extension: string;
  size: number;
  status: FileStatus;
  error?: string;
  metadata: FileMetadata;
  created_at: string;
  updated_at: string;
}

// Conversion Types
export interface ConversionOptions {
  ocr_engine?: string;
  whisper_model?: string;
  output_directory?: string;
}

export interface ConversionCreate {
  input_type: 'folder' | 'files';
  folder_path?: string;
  selected_files?: string[];
  output_format: OutputFormat;
  output_directory: string;
  options?: ConversionOptions;
}

export interface Conversion {
  id: string;
  input_type: string;
  folder_path?: string;
  output_format: OutputFormat;
  output_directory: string;
  status: ConversionStatus;
  progress: number;
  total_files: number;
  processed_files: number;
  successful_files: number;
  failed_files: number;
  started_at?: string;
  completed_at?: string;
  estimated_time_remaining?: number;
  created_at: string;
}

export interface ConversionDetail extends Conversion {
  files: FileInfo[];
  errors: string[];
}

export interface ConversionListResponse {
  total: number;
  limit: number;
  offset: number;
  conversions: Conversion[];
}

// Result Types
export interface ConversionResult {
  id: string;
  conversion_id: string;
  file_id: string;
  original_filename: string;
  output_filename: string;
  file_type: FileType;
  output_format: string;
  error?: string;
  processing_time?: number;
  created_at: string;
}

export interface ResultDetail extends ConversionResult {
  output_path: string;
  text_content?: string;
}

export interface ResultListResponse {
  total: number;
  limit: number;
  offset: number;
  results: ConversionResult[];
}

// API Response Types
export interface ApiResponse<T> {
  data?: T;
  error?: string;
  message?: string;
}

// Folder Validation Types
export interface FolderFileEntry {
  name: string;
  path: string;
  relative_path: string;
  type: string;
  size: number;
  extension: string;
}

export interface FolderValidation {
  valid: boolean;
  path?: string;
  recursive?: boolean;
  error?: string;
  total_files: number;
  supported_files: number;
  files_by_type: Record<string, number>;
  files?: FolderFileEntry[];
  errors: string[];
}

// Format Types
export interface SupportedFormats {
  video: string[];
  audio: string[];
  image: string[];
  pdf: string[];
}

// WebSocket Types
export interface ProgressMessage {
  type: 'progress' | 'status' | 'error' | 'complete';
  conversion_id: string;
  progress?: number;
  status?: ConversionStatus;
  file_id?: string;
  file_name?: string;
  message?: string;
  error?: string;
}

// Component Props Types
export interface FolderSelectorProps {
  onFolderSelect: (folderPath: string, validation: FolderValidation) => void;
  disabled?: boolean;
}

export interface FileSelectorProps {
  onFilesSelect: (files: string[]) => void;
  disabled?: boolean;
}

export interface OutputFormatSelectorProps {
  value: OutputFormat;
  onChange: (format: OutputFormat) => void;
  disabled?: boolean;
  fileType?: FileType;
}

export interface OutputFolderSelectorProps {
  onDirectoryChange: (directory: string) => void;
  disabled?: boolean;
}

export interface ConversionProgressProps {
  conversion: ConversionDetail;
  onComplete?: () => void;
  onPause?: () => void;
  onResume?: () => void;
  onCancel?: () => void;
}

export interface ResultsListProps {
  results: ConversionResult[];
  onDownload?: (resultId: string) => void;
  onDownloadAll?: () => void;
}

// Hook Types
export interface UseConversionReturn {
  conversion: ConversionDetail | null;
  loading: boolean;
  error: string | null;
  createConversion: (data: ConversionCreate) => Promise<ConversionDetail>;
  cancelConversion: () => Promise<void>;
  pauseConversion: () => Promise<void>;
  resumeConversion: () => Promise<void>;
}

export interface UseProgressReturn {
  progress: number;
  status: ConversionStatus;
  currentFile?: string;
  error?: string;
  connect: (conversionId: string) => void;
  disconnect: () => void;
}
