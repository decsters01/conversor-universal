/**
 * WebSocket Service for real-time conversion progress
 */

import { ProgressMessage, ConversionStatus } from '../types';

// WebSocket Configuration
const WS_BASE_URL = process.env.REACT_APP_WS_URL || 'ws://localhost:8000/ws';
const WS_RECONNECT_DELAY = 3000; // 3 seconds
const WS_MAX_RECONNECT_ATTEMPTS = 5;

// Message handlers type
type MessageHandler = (message: ProgressMessage) => void;
type ErrorHandler = (error: Event) => void;
type CloseHandler = (event: CloseEvent) => void;

/**
 * WebSocket client for conversion progress
 */
export class ConversionWebSocket {
  private ws: WebSocket | null = null;
  private conversionId: string | null = null;
  private reconnectAttempts: number = 0;
  private reconnectTimeout: NodeJS.Timeout | null = null;
  private messageHandlers: MessageHandler[] = [];
  private errorHandlers: ErrorHandler[] = [];
  private closeHandlers: CloseHandler[] = [];

  /**
   * Connect to WebSocket for a specific conversion
   */
  connect(conversionId: string): void {
    this.conversionId = conversionId;
    this.reconnectAttempts = 0;
    this.createConnection();
  }

  /**
   * Create WebSocket connection
   */
  private createConnection(): void {
    if (!this.conversionId) {
      console.error('Cannot connect: conversionId is not set');
      return;
    }

    const url = `${WS_BASE_URL}/conversions/${this.conversionId}`;

    try {
      this.ws = new WebSocket(url);

      this.ws.onopen = () => {
        console.log(`WebSocket connected for conversion ${this.conversionId}`);
        this.reconnectAttempts = 0;
      };

      this.ws.onmessage = (event: MessageEvent) => {
        try {
          const message: ProgressMessage = JSON.parse(event.data);
          this.notifyMessageHandlers(message);
        } catch (error) {
          console.error('Failed to parse WebSocket message:', error);
        }
      };

      this.ws.onerror = (event: Event) => {
        console.error('WebSocket error:', event);
        this.notifyErrorHandlers(event);
      };

      this.ws.onclose = (event: CloseEvent) => {
        console.log('WebSocket closed:', event.code, event.reason);
        this.notifyCloseHandlers(event);

        // Attempt to reconnect if not intentionally closed
        if (event.code !== 1000 && this.reconnectAttempts < WS_MAX_RECONNECT_ATTEMPTS) {
          this.scheduleReconnect();
        }
      };
    } catch (error) {
      console.error('Failed to create WebSocket:', error);
    }
  }

  /**
   * Schedule reconnection attempt
   */
  private scheduleReconnect(): void {
    if (this.reconnectTimeout) {
      clearTimeout(this.reconnectTimeout);
    }

    this.reconnectAttempts++;
    console.log(
      `Scheduling reconnect attempt ${this.reconnectAttempts}/${WS_MAX_RECONNECT_ATTEMPTS}`
    );

    this.reconnectTimeout = setTimeout(() => {
      this.createConnection();
    }, WS_RECONNECT_DELAY);
  }

  /**
   * Send message to server
   */
  send(message: string): void {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(message);
    } else {
      console.warn('WebSocket is not connected');
    }
  }

  /**
   * Disconnect WebSocket
   */
  disconnect(): void {
    if (this.reconnectTimeout) {
      clearTimeout(this.reconnectTimeout);
      this.reconnectTimeout = null;
    }

    if (this.ws) {
      this.ws.close(1000, 'Client disconnected');
      this.ws = null;
    }

    this.conversionId = null;
    this.reconnectAttempts = 0;
  }

  /**
   * Cancel conversion via WebSocket
   */
  cancel(): void {
    this.send('cancel');
  }

  /**
   * Pause conversion via WebSocket
   */
  pause(): void {
    this.send('pause');
  }

  /**
   * Resume conversion via WebSocket
   */
  resume(): void {
    this.send('resume');
  }

  /**
   * Add message handler
   */
  onMessage(handler: MessageHandler): () => void {
    this.messageHandlers.push(handler);
    return () => {
      this.messageHandlers = this.messageHandlers.filter(h => h !== handler);
    };
  }

  /**
   * Add error handler
   */
  onError(handler: ErrorHandler): () => void {
    this.errorHandlers.push(handler);
    return () => {
      this.errorHandlers = this.errorHandlers.filter(h => h !== handler);
    };
  }

  /**
   * Add close handler
   */
  onClose(handler: CloseHandler): () => void {
    this.closeHandlers.push(handler);
    return () => {
      this.closeHandlers = this.closeHandlers.filter(h => h !== handler);
    };
  }

  /**
   * Notify message handlers
   */
  private notifyMessageHandlers(message: ProgressMessage): void {
    this.messageHandlers.forEach(handler => {
      try {
        handler(message);
      } catch (error) {
        console.error('Error in message handler:', error);
      }
    });
  }

  /**
   * Notify error handlers
   */
  private notifyErrorHandlers(event: Event): void {
    this.errorHandlers.forEach(handler => {
      try {
        handler(event);
      } catch (error) {
        console.error('Error in error handler:', error);
      }
    });
  }

  /**
   * Notify close handlers
   */
  private notifyCloseHandlers(event: CloseEvent): void {
    this.closeHandlers.forEach(handler => {
      try {
        handler(event);
      } catch (error) {
        console.error('Error in close handler:', error);
      }
    });
  }

  /**
   * Get connection state
   */
  get isConnected(): boolean {
    return this.ws?.readyState === WebSocket.OPEN;
  }

  /**
   * Get current conversion ID
   */
  get currentConversionId(): string | null {
    return this.conversionId;
  }
}

// Singleton instance
let wsInstance: ConversionWebSocket | null = null;

/**
 * Get WebSocket singleton instance
 */
export const getWebSocket = (): ConversionWebSocket => {
  if (!wsInstance) {
    wsInstance = new ConversionWebSocket();
  }
  return wsInstance;
};

/**
 * Utility functions
 */
export const wsUtils = {
  /**
   * Parse progress message
   */
  parseProgress: (message: ProgressMessage): number => {
    return message.progress || 0;
  },

  /**
   * Get status from message
   */
  getStatus: (message: ProgressMessage): ConversionStatus | undefined => {
    return message.status;
  },

  /**
   * Check if conversion is complete
   */
  isComplete: (message: ProgressMessage): boolean => {
    return message.type === 'complete' || message.status === ConversionStatus.COMPLETED;
  },

  /**
   * Check if conversion has error
   */
  hasError: (message: ProgressMessage): boolean => {
    return message.type === 'error' || message.status === ConversionStatus.FAILED;
  },

  /**
   * Format progress percentage
   */
  formatProgress: (progress: number): string => {
    return `${Math.round(progress * 100)}%`;
  },
};

export default getWebSocket;
