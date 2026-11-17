const { _electron } = require('@playwright/test');
const path = require('node:path');
const fs = require('node:fs');
(async () => {
  const root = path.resolve(__dirname, '../..');
  const env = { ...process.env }; delete env.ELECTRON_RUN_AS_NODE;
  const app = await _electron.launch({ executablePath: path.join(root, 'output/desktop/win-unpacked/Carelane.exe'), env, timeout: 120000 });
  try {
    const window = await app.firstWindow();
    await window.getByText('One place. A clearer care journey.', { exact: true }).waitFor({ timeout: 120000 });
    await window.getByRole('button', { name: 'Open hospital reception', exact: true }).click();
    await window.getByText('Reception sign in', { exact: true }).waitFor();
    await window.screenshot({ path: path.join(root, 'reports/app/windows-desktop.png') });
    fs.writeFileSync(path.join(root, 'reports/app/desktop-check.json'), JSON.stringify({ passed: true, checks: ['Packaged Windows application launches', 'Workspace chooser loads', 'Reception sign-in opens'], limitation: 'Uses separately running local backend and Expo web server.' }, null, 2));
    console.log('Packaged Windows application launch verified.');
  } finally { await app.close(); }
})().catch(e => { console.error(e); process.exitCode = 1; });
