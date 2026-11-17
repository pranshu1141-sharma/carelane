const { app, BrowserWindow, shell, dialog } = require('electron');
const { spawn } = require('node:child_process');
const path = require('node:path');
const fs = require('node:fs');
const url = process.env.CARELANE_URL || 'http://localhost:8081';
async function start() {
  if (url === 'http://localhost:8081') {
    const root = process.env.CARELANE_PROJECT_ROOT || (app.isPackaged
      ? path.resolve(path.dirname(process.env.PORTABLE_EXECUTABLE_FILE || app.getPath('exe')), '../..')
      : path.resolve(__dirname, '..'));
    const launcher = path.join(root, 'scripts', 'start_patient_app.ps1');
    try {
      const responses = await Promise.all([fetch(url, { signal: AbortSignal.timeout(2000) }), fetch('http://127.0.0.1:8001/health', { signal: AbortSignal.timeout(2000) })]);
      if (responses.some(response => !response.ok) || (await responses[1].json()).app !== 'carelane-demo') throw new Error('Carelane service unavailable');
    }
    catch {
      if (!fs.existsSync(launcher)) {
        dialog.showErrorBox('Carelane service is unavailable', 'Start the Carelane backend and website, or set CARELANE_PROJECT_ROOT to your project folder.');
        app.quit(); return;
      }
      await new Promise((resolve, reject) => {
        const child = spawn('powershell.exe', ['-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', launcher, '-NoBrowser'], { windowsHide: true });
        child.on('error', reject); child.on('exit', code => code === 0 ? resolve() : reject(new Error('Local service startup failed.')));
      });
    }
  }
  const win = new BrowserWindow({ width: 1360, height: 900, minWidth: 440, minHeight: 640,
    title: 'Carelane', autoHideMenuBar: true, webPreferences: { nodeIntegration: false, contextIsolation: true, sandbox: true } });
  win.webContents.setWindowOpenHandler(({ url: target }) => {
    if (target.startsWith('https://')) shell.openExternal(target);
    return { action: 'deny' };
  });
  win.webContents.on('will-navigate', (event, target) => {
    if (new URL(target).origin !== new URL(url).origin) { event.preventDefault(); if (target.startsWith('https://')) shell.openExternal(target); }
  });
  win.webContents.session.setPermissionRequestHandler((_contents, _permission, callback) => callback(false));
  await win.loadURL(url);
}
app.whenReady().then(start).catch(e => { dialog.showErrorBox('Carelane could not start', e.message); app.quit(); });
app.on('window-all-closed', () => app.quit());
