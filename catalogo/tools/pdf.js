// Renderiza o catalogo HTML em PDF A4 usando Playwright.
// Uso: NODE_PATH=$(npm root -g) node pdf.js <entrada.html> <saida.pdf>
const { chromium } = require('playwright');
(async () => {
  const [, , src, out] = process.argv;
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto('file://' + src, { waitUntil: 'load' });
  await page.emulateMedia({ media: 'print' });
  await page.pdf({ path: out, format: 'A4', printBackground: true });
  await browser.close();
})();
