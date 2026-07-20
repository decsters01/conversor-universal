/**
 * Electron main process — Conversor Universal desktop shell.
 *
 * Security:
 * - contextIsolation: true
 * - nodeIntegration: false
 * - sandbox: true
 * - Backend spawn bound to 127.0.0.1 only
 *
 * Production (app.isPackaged): Python/FFmpeg/Whisper/frontend via process.resourcesPath.
 * Dev: venv do repo + frontend build local ou ELECTRON_START_URL (:3000).
 */

const { app, BrowserWindow, dialog, ipcMain, session, Menu } = require("electron");
const path = require("path");
const fs = require("fs");
const crypto = require("crypto");
const { spawn } = require("child_process");
const http = require("http");
const { applyContentSecurityPolicy } = require("./csp");

const BACKEND_HOST = "127.0.0.1";
const BACKEND_PORT = Number(process.env.BACKEND_PORT || 8000);
const BACKEND_URL = `http://${BACKEND_HOST}:${BACKEND_PORT}`;
const HEALTH_URL = `${BACKEND_URL}/health`;

/** @type {import('child_process').ChildProcess | null} */
let backendProcess = null;
/** @type {BrowserWindow | null} */
let mainWindow = null;

function repoRoot() {
  return path.resolve(__dirname, "..", "..");
}

function isPackaged() {
  return app.isPackaged;
}

function resourcesRoot() {
  return isPackaged() ? process.resourcesPath : repoRoot();
}

function backendDir() {
  if (isPackaged()) {
    return path.join(process.resourcesPath, "backend");
  }
  return path.join(repoRoot(), "backend");
}

function pythonExecutable() {
  if (isPackaged()) {
    return path.join(process.resourcesPath, "python", "python.exe");
  }
  const win = process.platform === "win32";
  const venvPython = path.join(
    backendDir(),
    "venv",
    win ? "Scripts" : "bin",
    win ? "python.exe" : "python"
  );
  if (fs.existsSync(venvPython)) {
    return venvPython;
  }
  return win ? "python" : "python3";
}

function ffmpegBinDir() {
  if (isPackaged()) {
    return path.join(process.resourcesPath, "ffmpeg", "bin");
  }
  // Dev: opcional staging ou PATH do sistema
  const stagingBin = path.join(repoRoot(), "staging", "ffmpeg", "bin");
  if (fs.existsSync(path.join(stagingBin, "ffmpeg.exe"))) {
    return stagingBin;
  }
  return null;
}

function whisperDownloadRoot() {
  if (isPackaged()) {
    return path.join(process.resourcesPath, "whisper");
  }
  const staging = path.join(repoRoot(), "staging", "whisper");
  if (fs.existsSync(staging)) {
    return staging;
  }
  return null;
}

function frontendDevUrl() {
  return process.env.ELECTRON_START_URL || "http://127.0.0.1:3000";
}

function frontendBuildIndex() {
  if (isPackaged()) {
    return path.join(process.resourcesPath, "frontend", "index.html");
  }
  return path.join(repoRoot(), "frontend", "build", "index.html");
}

/**
 * First-launch: SECRET_KEY em %APPDATA%/ConversorUniversal/ (nunca no instalador).
 * @returns {{ configDir: string, secretKey: string }}
 */
function ensureUserConfig() {
  const configDir = path.join(app.getPath("appData"), "ConversorUniversal");
  const envPath = path.join(configDir, "user.env");
  fs.mkdirSync(configDir, { recursive: true });

  let secretKey = null;
  if (fs.existsSync(envPath)) {
    const raw = fs.readFileSync(envPath, "utf8");
    const match = raw.match(/^SECRET_KEY=(.+)$/m);
    if (match && match[1] && match[1].trim()) {
      secretKey = match[1].trim();
    }
  }

  if (!secretKey) {
    secretKey = crypto.randomBytes(32).toString("hex");
    const body = [
      "# Gerado automaticamente no first-launch — não compartilhe",
      `SECRET_KEY=${secretKey}`,
      "",
    ].join("\n");
    fs.writeFileSync(envPath, body, { encoding: "utf8", mode: 0o600 });
  }

  return { configDir, secretKey };
}

function buildBackendEnv(secretKey) {
  const ffmpegBin = ffmpegBinDir();
  const whisperRoot = whisperDownloadRoot();
  const pathParts = [];
  if (ffmpegBin) {
    pathParts.push(ffmpegBin);
  }
  if (process.env.PATH) {
    pathParts.push(process.env.PATH);
  }

  /** @type {NodeJS.ProcessEnv} */
  const env = {
    ...process.env,
    // Sempre localhost — ignora BACKEND_HOST=0.0.0.0 do ambiente do sistema
    BACKEND_HOST,
    BACKEND_PORT: String(BACKEND_PORT),
    SECRET_KEY: secretKey,
    CORS_ORIGINS: [
      "http://127.0.0.1:3000",
      "http://localhost:3000",
      "http://127.0.0.1:8000",
      "file://",
    ].join(","),
    PATH: pathParts.join(path.delimiter),
  };

  if (ffmpegBin) {
    const ffmpegExe = path.join(ffmpegBin, "ffmpeg.exe");
    const ffprobeExe = path.join(ffmpegBin, "ffprobe.exe");
    env.FFMPEG_BINARY = ffmpegExe;
    env.FFPROBE_BINARY = ffprobeExe;
    env.FFMPEG_PATH = ffmpegExe;
  }

  if (whisperRoot) {
    env.WHISPER_DOWNLOAD_ROOT = whisperRoot;
    env.HF_HOME = whisperRoot;
    env.HUGGINGFACE_HUB_CACHE = path.join(whisperRoot, "hub");
  }

  // Dados de usuário fora do pacote instalado
  const userData = path.join(app.getPath("appData"), "ConversorUniversal");
  env.OUTPUT_DIR = path.join(userData, "output");
  env.TEMP_DIR = path.join(userData, "temp");
  env.LOG_FILE = path.join(userData, "logs", "conversor.log");

  return env;
}

function waitForHealth(timeoutMs = 60000) {
  const started = Date.now();
  return new Promise((resolve, reject) => {
    const attempt = () => {
      const req = http.get(HEALTH_URL, (res) => {
        res.resume();
        if (res.statusCode && res.statusCode >= 200 && res.statusCode < 500) {
          resolve(true);
          return;
        }
        retry();
      });
      req.on("error", retry);
      req.setTimeout(2000, () => {
        req.destroy();
        retry();
      });
    };

    const retry = () => {
      if (Date.now() - started > timeoutMs) {
        reject(
          new Error(
            `Backend não respondeu em ${HEALTH_URL} dentro de ${timeoutMs}ms`
          )
        );
        return;
      }
      setTimeout(attempt, 500);
    };

    attempt();
  });
}

function startBackend(secretKey) {
  if (backendProcess) {
    return;
  }

  const cwd = backendDir();
  const python = pythonExecutable();

  if (isPackaged() && !fs.existsSync(python)) {
    dialog.showErrorBox(
      "Runtime Python ausente",
      `Não foi encontrado o Python empacotado:\n${python}\n\nReinstale o Conversor Universal.`
    );
    return;
  }

  const ffmpegBin = ffmpegBinDir();
  if (isPackaged() && (!ffmpegBin || !fs.existsSync(path.join(ffmpegBin, "ffmpeg.exe")))) {
    dialog.showErrorBox(
      "FFmpeg ausente",
      "O FFmpeg empacotado não foi encontrado em resources/ffmpeg/bin.\nReinstale o aplicativo."
    );
    return;
  }

  const args = [
    "-m",
    "uvicorn",
    "src.main:app",
    "--host",
    BACKEND_HOST,
    "--port",
    String(BACKEND_PORT),
  ];

  const env = buildBackendEnv(secretKey);
  // Python embeddable ignora cwd no sys.path; força o pacote `src` do backend
  env.PYTHONPATH = cwd;
  env.PYTHONHOME = isPackaged()
    ? path.join(process.resourcesPath, "python")
    : env.PYTHONHOME;

  backendProcess = spawn(python, args, {
    cwd,
    env,
    stdio: ["ignore", "pipe", "pipe"],
    windowsHide: true,
  });

  backendProcess.stdout.on("data", (chunk) => {
    console.log(`[backend] ${chunk.toString().trimEnd()}`);
  });
  backendProcess.stderr.on("data", (chunk) => {
    const text = chunk.toString().trimEnd();
    console.error(`[backend] ${text}`);
    try {
      const logDir = path.join(app.getPath("appData"), "ConversorUniversal", "logs");
      fs.mkdirSync(logDir, { recursive: true });
      fs.appendFileSync(path.join(logDir, "backend-stderr.log"), `${text}\n`, "utf8");
    } catch {
      // ignore
    }
  });
  backendProcess.on("exit", (code, signal) => {
    console.log(`[backend] exited code=${code} signal=${signal}`);
    backendProcess = null;
    if (code && code !== 0) {
      dialog.showErrorBox(
        "Backend encerrou com erro",
        `O processo Python saiu com código ${code}.\n` +
          `Veja o log em:\n%APPDATA%\\ConversorUniversal\\logs\\backend-stderr.log`
      );
    }
  });
  backendProcess.on("error", (err) => {
    console.error("[backend] spawn error:", err);
    dialog.showErrorBox(
      "Falha ao iniciar o backend",
      `${err.message}\n\nSe um antivírus bloqueou python.exe/ffmpeg.exe empacotados, ` +
        `adicione uma exclusão para a pasta de instalação.`
    );
  });
}

function stopBackend() {
  if (!backendProcess) {
    return;
  }
  try {
    if (process.platform === "win32") {
      spawn("taskkill", ["/pid", String(backendProcess.pid), "/f", "/t"]);
    } else {
      backendProcess.kill("SIGTERM");
    }
  } catch (err) {
    console.error("Failed to stop backend:", err);
  }
  backendProcess = null;
}

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    minWidth: 900,
    minHeight: 600,
    title: "Conversor Universal",
    // Remove a barra File/Edit/View padrão do Electron (visual amador)
    autoHideMenuBar: true,
    webPreferences: {
      preload: path.join(__dirname, "preload.js"),
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true,
      webSecurity: true,
      allowRunningInsecureContent: false,
    },
  });

  const buildIndex = frontendBuildIndex();

  if (isPackaged()) {
    if (!fs.existsSync(buildIndex)) {
      dialog.showErrorBox(
        "Interface ausente",
        `Não foi encontrado o frontend de produção:\n${buildIndex}\n\nReinstale o Conversor Universal.`
      );
    } else {
      mainWindow.loadFile(buildIndex);
    }
  } else if (process.env.ELECTRON_START_URL) {
    mainWindow.loadURL(process.env.ELECTRON_START_URL);
  } else if (fs.existsSync(buildIndex)) {
    mainWindow.loadFile(buildIndex);
  } else {
    mainWindow.loadURL(frontendDevUrl());
  }

  mainWindow.on("closed", () => {
    mainWindow = null;
  });
}

function registerIpc() {
  ipcMain.handle("dialog:selectFolder", async (_event, title) => {
    const result = await dialog.showOpenDialog(mainWindow || undefined, {
      title:
        typeof title === "string" && title.trim()
          ? title.trim()
          : "Selecionar Pasta",
      properties: ["openDirectory", "createDirectory"],
    });
    if (result.canceled || !result.filePaths || result.filePaths.length === 0) {
      return null;
    }
    return result.filePaths[0];
  });

  ipcMain.handle("dialog:selectFiles", async (_event, title) => {
    const result = await dialog.showOpenDialog(mainWindow || undefined, {
      title:
        typeof title === "string" && title.trim()
          ? title.trim()
          : "Selecionar Arquivos",
      properties: ["openFile", "multiSelections"],
      filters: [
        {
          name: "Arquivos suportados",
          extensions: [
            "mp4", "avi", "mkv", "mov", "wmv", "flv", "webm", "m4v",
            "mp3", "wav", "flac", "aac", "ogg", "wma", "m4a", "opus",
            "jpg", "jpeg", "png", "gif", "bmp", "webp", "tiff", "tif",
            "pdf",
          ],
        },
        { name: "Todos os arquivos", extensions: ["*"] },
      ],
    });
    if (result.canceled || !result.filePaths || result.filePaths.length === 0) {
      return [];
    }
    return result.filePaths;
  });

  ipcMain.handle("app:getBackendUrl", async () => BACKEND_URL);
}

async function bootstrap() {
  applyContentSecurityPolicy(session.defaultSession);
  registerIpc();

  const { secretKey } = ensureUserConfig();
  startBackend(secretKey);

  try {
    await waitForHealth();
  } catch (err) {
    console.error(err);
    const hint = isPackaged()
      ? "Verifique se o antivírus não bloqueou o Python/FFmpeg empacotados e reinstale se necessário."
      : "Verifique o venv do backend e dependências (FFmpeg/Whisper).\nRode: scripts\\first-run-setup.ps1 (apenas desenvolvimento).";
    dialog.showErrorBox(
      "Backend indisponível",
      `${err.message}\n\n${hint}`
    );
  }

  createWindow();
}

const gotLock = app.requestSingleInstanceLock();
if (!gotLock) {
  app.quit();
} else {
  app.on("second-instance", () => {
    if (mainWindow) {
      if (mainWindow.isMinimized()) mainWindow.restore();
      mainWindow.focus();
    }
  });

  app.whenReady().then(() => {
    // Esconde o menu nativo File/Edit/View/Window/Help — app desktop, não wrapper Electron
    Menu.setApplicationMenu(null);
    return bootstrap();
  });

  app.on("window-all-closed", () => {
    stopBackend();
    if (process.platform !== "darwin") {
      app.quit();
    }
  });

  app.on("before-quit", () => {
    stopBackend();
  });

  app.on("activate", () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow();
    }
  });
}
