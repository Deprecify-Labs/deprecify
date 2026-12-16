import { copyFileSync, existsSync } from 'node:fs';
import { resolve } from 'node:path';

const distDir = resolve(process.cwd(), 'dist');
const indexHtml = resolve(distDir, 'index.html');
const notFoundHtml = resolve(distDir, '404.html');

if (!existsSync(indexHtml)) {
  console.error('scripts/spa-fallback.mjs: dist/index.html not found.');
  process.exit(1);
}

copyFileSync(indexHtml, notFoundHtml);
console.log('Created dist/404.html from dist/index.html');
