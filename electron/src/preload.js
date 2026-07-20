/**
 * Preload — expose a minimal desktop API to the sandboxed renderer.
 * contextIsolation: true | nodeIntegration: false
 */

const { contextBridge, ipcRenderer } = require("electron");

contextBridge.exposeInMainWorld("desktopAPI", {
  /**
   * Open native folder dialog. Returns path string or null if cancelled.
   * @param {string} [title]
   * @returns {Promise<string|null>}
   */
  selectFolder: (title) => ipcRenderer.invoke("dialog:selectFolder", title || "Selecionar Pasta"),

  /**
   * Open native multi-file dialog. Returns absolute paths (empty if cancelled).
   * @param {string} [title]
   * @returns {Promise<string[]>}
   */
  selectFiles: (title) => ipcRenderer.invoke("dialog:selectFiles", title || "Selecionar Arquivos"),

  /**
   * Whether running inside Electron shell.
   * @returns {boolean}
   */
  isElectron: true,

  /**
   * Backend base URL forced by main process (localhost only).
   * @returns {Promise<string>}
   */
  getBackendUrl: () => ipcRenderer.invoke("app:getBackendUrl"),
});
