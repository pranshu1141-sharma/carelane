const { chromium } = require('@playwright/test');
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const root = path.resolve(__dirname, '../..');
(async () => {
  const accounts = JSON.parse(fs.readFileSync(path.join(root, '.env.demo.json'), 'utf8'));
  const browser = await chromium.launch({ executablePath: process.env.CARELANE_CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true });
  const errors = [];
  const checks = [];
  try {
    for (const account of accounts) {
      const context = await browser.newContext({ viewport: { width: 1440, height: 1000 } });
      const page = await context.newPage();
      page.setDefaultTimeout(60000);
      page.on('pageerror', e => errors.push(e.message));
      await page.goto('http://localhost:8081');
      await page.getByRole('button', { name: account.role === 'admin' ? 'Open platform administration' : 'Open hospital reception', exact: true }).click();
      await page.getByLabel('Staff email', { exact: true }).fill(account.email);
      await page.getByLabel('Staff password', { exact: true }).fill(account.password);
      await page.getByRole('button', { name: 'Sign in', exact: true }).click();
      await page.getByText(account.role === 'admin' ? 'Platform overview' : 'Your reception desk', { exact: true }).waitFor();
      if (account.role === 'admin') { await page.getByRole('button', { name: 'Manage staff', exact: true }).click(); await page.getByText('Staff accounts', { exact: true }).waitFor(); }
      await page.screenshot({ path: path.join(root, `reports/app/${account.role}-workspace.png`), fullPage: true });
      if (account.role === 'reception') await page.route('**/api/staff/logout', route => route.abort());
      await page.getByRole('button', { name: 'Sign out', exact: true }).click();
      await page.getByText('One place. A clearer care journey.', { exact: true }).waitFor({ timeout: 5000 });
      checks.push(`${account.role} sign in, dashboard and sign out`);
      await context.close();
    }
    const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
    await page.goto('http://localhost:8081');
    await page.getByRole('button', { name: 'Open for you', exact: true }).click();
    await page.getByRole('button', { name: 'Real hospital directory', exact: true }).click();
    await page.getByText('Manipal Hospital Patiala', { exact: true }).first().waitFor();
    await page.getByRole('button', { name: 'Patiala', exact: true }).click();
    await page.getByText('Dr. Anurag Jindal', { exact: true }).waitFor();
    assert.equal(await page.getByText('Fortis Hospital Noida', { exact: true }).count(), 0);
    await page.screenshot({ path: path.join(root, 'reports/app/directory-mobile.png'), fullPage: true });
    checks.push('Public directory and Patiala city filter');
    assert.deepEqual(errors, []);
    const result = { passed: true, checks, browserErrors: errors };
    fs.writeFileSync(path.join(root, 'reports/app/workspace-checks.json'), JSON.stringify(result, null, 2));
    console.log(JSON.stringify(result));
  } finally { await browser.close(); }
})().catch(e => { console.error(e); process.exitCode = 1; });
