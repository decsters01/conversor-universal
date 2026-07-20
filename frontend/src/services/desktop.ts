/**
 * Desktop (Electron) helpers for the renderer.
 */

export interface DesktopAPI {
  selectFolder: (title?: string) => Promise<string | null>;
  selectFiles: (title?: string) => Promise<string[]>;
  isElectron: boolean;
  getBackendUrl: () => Promise<string>;
}

declare global {
  interface Window {
    desktopAPI?: DesktopAPI;
  }
}

export function isElectronShell(): boolean {
  return Boolean(window.desktopAPI?.isElectron);
}

/**
 * Prefer Electron native dialog; returns null if cancelled or unavailable.
 */
export async function selectFolderNative(title: string): Promise<string | null | undefined> {
  if (!window.desktopAPI?.selectFolder) {
    return undefined;
  }
  return window.desktopAPI.selectFolder(title);
}

/**
 * Prefer Electron native multi-file dialog.
 * Returns undefined if IPC unavailable; empty array if cancelled.
 */
export async function selectFilesNative(title: string): Promise<string[] | undefined> {
  if (!window.desktopAPI?.selectFiles) {
    return undefined;
  }
  return window.desktopAPI.selectFiles(title);
}
