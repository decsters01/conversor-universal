/**
 * Jest setup file for Conversor Universal tests
 */

import '@testing-library/jest-dom';

// Mock IntersectionObserver
class MockIntersectionObserver {
  observe = jest.fn();
  disconnect = jest.fn();
  unobserve = jest.fn();
}

Object.defineProperty(window, 'IntersectionObserver', {
  writable: true,
  configurable: true,
  value: MockIntersectionObserver,
});

// Mock ResizeObserver
class MockResizeObserver {
  observe = jest.fn();
  disconnect = jest.fn();
  unobserve = jest.fn();
}

Object.defineProperty(window, 'ResizeObserver', {
  writable: true,
  configurable: true,
  value: MockResizeObserver,
});

// Mock matchMedia
Object.defineProperty(window, 'matchMedia', {
  writable: true,
  value: jest.fn().mockImplementation(query => ({
    matches: false,
    media: query,
    onchange: null,
    addListener: jest.fn(),
    removeListener: jest.fn(),
    addEventListener: jest.fn(),
    removeEventListener: jest.fn(),
    dispatchEvent: jest.fn(),
  })),
});

// Mock scrollTo
window.scrollTo = jest.fn();

// Mock URL.createObjectURL
URL.createObjectURL = jest.fn(() => 'mock-url');
URL.revokeObjectURL = jest.fn();

// Mock Blob
global.Blob = jest.fn().mockImplementation((parts, options) => ({
  parts,
  options,
  size: parts ? parts.reduce((acc: number, part: any) => acc + (part.length || 0), 0) : 0,
  type: options?.type || '',
}));

// Mock File
global.File = jest.fn().mockImplementation((parts, name, options) => ({
  name,
  size: parts ? parts.reduce((acc: number, part: any) => acc + (part.length || 0), 0) : 0,
  type: options?.type || '',
  lastModified: Date.now(),
}));

// Mock FileReader
class MockFileReader {
  result: string | ArrayBuffer | null = null;
  error: any = null;
  readyState: number = 0;
  onload: ((event: any) => void) | null = null;
  onerror: ((event: any) => void) | null = null;
  onabort: ((event: any) => void) | null = null;

  readAsDataURL = jest.fn().mockImplementation(function(this: MockFileReader) {
    this.readyState = 2;
    this.result = 'data:image/jpeg;base64,mock-base64';
    if (this.onload) {
      this.onload({ target: this });
    }
  });

  readAsText = jest.fn().mockImplementation(function(this: MockFileReader) {
    this.readyState = 2;
    this.result = 'mock text content';
    if (this.onload) {
      this.onload({ target: this });
    }
  });

  abort = jest.fn();
}

Object.defineProperty(window, 'FileReader', {
  writable: true,
  value: MockFileReader,
});

// Mock WebSocket
class MockWebSocket {
  url: string;
  readyState: number = 0;
  onopen: ((event: any) => void) | null = null;
  onclose: ((event: any) => void) | null = null;
  onmessage: ((event: any) => void) | null = null;
  onerror: ((event: any) => void) | null = null;

  constructor(url: string) {
    this.url = url;
    setTimeout(() => {
      this.readyState = 1;
      if (this.onopen) {
        this.onopen({ target: this });
      }
    }, 0);
  }

  send = jest.fn();
  close = jest.fn().mockImplementation(() => {
    this.readyState = 3;
    if (this.onclose) {
      this.onclose({ target: this, code: 1000, reason: '' });
    }
  });
}

Object.defineProperty(window, 'WebSocket', {
  writable: true,
  value: MockWebSocket,
});

// Suppress console.error in tests (optional)
// const originalError = console.error;
// beforeAll(() => {
//   console.error = (...args: any[]) => {
//     if (/Warning.*not wrapped in act/.test(args[0])) {
//       return;
//     }
//     originalError.call(console, ...args);
//   };
// });
//
// afterAll(() => {
//   console.error = originalError;
// });
