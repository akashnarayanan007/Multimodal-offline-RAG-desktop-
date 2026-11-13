const { app, BrowserWindow, ipcMain, shell } = require('electron');
const path = require('path');
const { spawn } = require('child_process');
const portfinder = require('portfinder');
const fs = require('fs');

// Prevent Linux driver bugs
app.disableHardwareAcceleration();

let mainWindow;
let sidecarProcess;
let fastApiPort = null;

async function startPythonBackend() {
  try {
    fastApiPort = await portfinder.getPortPromise({ port: 8000, stopPort: 9000 });
    console.log(`Found open port for FastAPI: ${fastApiPort}`);

    const userDataPath = app.getPath('userData');
    
    let backendDir = path.join(__dirname, '..', 'backend');
    if (app.isPackaged) {
      backendDir = path.join(process.resourcesPath, 'app.asar.unpacked', 'backend');
    }

    const os = require('os');
    const fs = require('fs');
    
    // Find absolute path to uv
    let uvPath = process.platform === 'win32' ? 'uv.exe' : 'uv';
    const homeDir = os.homedir();
    
    if (process.platform === 'win32') {
        const possiblePaths = [
            path.join(homeDir, '.cargo', 'bin', 'uv.exe'),
            path.join(homeDir, '.local', 'bin', 'uv.exe')
        ];
        for (const p of possiblePaths) {
            if (fs.existsSync(p)) {
                uvPath = p;
                break;
            }
        }
    } else {
        const possiblePaths = [
            '/usr/local/bin/uv',
            '/usr/bin/uv',
            path.join(homeDir, '.local', 'bin', 'uv'),
            path.join(homeDir, '.cargo', 'bin', 'uv')
        ];
        for (const p of possiblePaths) {
            if (fs.existsSync(p)) {
                uvPath = p;
                break;
            }
        }
    }
    console.log(`Resolved uv path: ${uvPath}`);

    const uvDir = path.dirname(uvPath);
    const pathDelimiter = process.platform === 'win32' ? ';' : ':';
    const customPath = (uvDir !== '.' && uvDir !== '') 
        ? `${uvDir}${pathDelimiter}${process.env.PATH || ''}` 
        : process.env.PATH;

    const customEnv = {
        ...process.env,
        PATH: customPath,
        VAULT_PATH: path.join(app.getPath('userData'), 'ingest_vault'),
        UV_PROJECT_ENVIRONMENT: path.join(app.getPath('userData'), '.venv')
    };

    console.log(`Starting backend in: ${backendDir}`);
    console.log(`VAULT_PATH: ${customEnv.VAULT_PATH}`);
    console.log(`UV_PROJECT_ENVIRONMENT: ${customEnv.UV_PROJECT_ENVIRONMENT}`);

    sidecarProcess = spawn(uvPath, [
        'run', '--frozen', 'uvicorn', 'api:app', 
        '--host', '127.0.0.1', 
        '--port', fastApiPort.toString()
    ], { 
        cwd: backendDir,
        env: customEnv
    });

    sidecarProcess.stdout.on('data', (data) => {
      console.log(`Backend stdout: ${data}`);
    });

    sidecarProcess.stderr.on('data', (data) => {
      console.error(`Backend stderr: ${data}`);
    });

    sidecarProcess.on('error', (err) => {
      console.error(`Failed to start backend process: ${err.message}`);
    });

    sidecarProcess.on('close', (code) => {
      console.log(`Backend process exited with code ${code}`);
    });
  } catch (error) {
    console.error('Failed to start python backend:', error);
  }
}

function waitForBackend(port, retries = 60, delay = 1000) {
  return new Promise((resolve) => {
    const http = require('http');
    let attempts = 0;
    let resolved = false;

    function tryConnect() {
      if (resolved) return;
      attempts++;
      console.log(`Waiting for backend... attempt ${attempts}/${retries}`);
      const req = http.get(`http://127.0.0.1:${port}/health`, (res) => {
        if (!resolved) {
          resolved = true;
          console.log(`Backend is ready (status ${res.statusCode})`);
          resolve();
        }
        res.resume(); // consume response data
      });
      req.on('error', () => {
        if (!resolved && attempts < retries) {
          setTimeout(tryConnect, delay);
        } else if (!resolved) {
          resolved = true;
          console.error('Backend did not start in time');
          resolve();
        }
      });
      req.setTimeout(2000, () => {
        req.destroy();
        if (!resolved && attempts < retries) {
          setTimeout(tryConnect, delay);
        } else if (!resolved) {
          resolved = true;
          resolve();
        }
      });
    }
    tryConnect();
  });
}

async function createWindow() {
  await startPythonBackend();
  await waitForBackend(fastApiPort);

  mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
    }
  });

  // Handle IPC request for the port
  ipcMain.handle('get-fastapi-port', () => fastApiPort);

  ipcMain.handle('open-evidence', async (event, source) => {
    const vaultPath = path.join(app.getPath('userData'), 'ingest_vault');
    const filePath = path.join(vaultPath, source.source_file);

    if (!fs.existsSync(filePath)) {
      return { status: 'error', message: 'File not found in vault.' };
    }

    try {
      if (source.file_type === '.pdf' && source.page != null) {
        // Most OS PDF viewers support #page=N when opened via file:// URL
        await shell.openExternal(`file://${filePath.replace(/\\/g, '/')}#page=${source.page}`);
      } else if (['.mp4', '.mov', '.avi', '.mkv', '.mp3', '.wav', '.m4a'].includes(source.file_type) && source.start_time != null) {
        // Open a small player window seeked to the timestamp
        const isVideo = ['.mp4', '.mov', '.avi', '.mkv'].includes(source.file_type);
        const playerWindow = new BrowserWindow({
          width: 640,
          height: isVideo ? 480 : 150,
          webPreferences: { contextIsolation: true }
        });
        const tag = isVideo ? 'video' : 'audio';
        const fileUrl = `file://${filePath.replace(/\\/g, '/')}`;
        const html = `
          <html><body style="margin:0;background:#0f172a;">
            <${tag} id="player" src="${fileUrl}" controls autoplay style="width:100%;height:100%;"></${tag}>
            <script>
              document.getElementById('player').addEventListener('loadedmetadata', function() {
                this.currentTime = ${source.start_time};
              });
            </script>
          </body></html>`;
        playerWindow.loadURL(`data:text/html;charset=utf-8,${encodeURIComponent(html)}`);
      } else {
        // Fallback: just open with default OS app (slides, images, docx)
        await shell.openPath(filePath);
      }
      return { status: 'success' };
    } catch (err) {
      return { status: 'error', message: err.message };
    }
  });

  if (app.isPackaged) {
    mainWindow.loadFile(path.join(__dirname, '..', 'dist', 'index.html'));
  } else {
    mainWindow.loadURL('http://localhost:5173');
  }
}

app.whenReady().then(() => {
  createWindow();

  app.on('activate', function () {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('window-all-closed', function () {
  if (process.platform !== 'darwin') app.quit();
});

app.on('will-quit', () => {
  if (sidecarProcess) {
    sidecarProcess.kill();
  }
});
