import { fileURLToPath, URL } from 'node:url'
import { readFile, writeFile } from 'node:fs/promises'

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import vueDevTools from 'vite-plugin-vue-devtools'
import path from 'path'
import tailwindcss from '@tailwindcss/vite'

const djangoTemplatePlugin = () => ({
  name: 'django-template',
  apply: 'build',
  async closeBundle() {
    const builtIndex = await readFile(
      path.resolve(__dirname, '../backend/static/frontend/index.html'),
      'utf8',
    )
    await writeFile(
      path.resolve(__dirname, '../backend/web/templates/index.html'),
      builtIndex.replace(/\r\n?/g, '\n'),
      'utf8',
    )
  },
})

// https://vite.dev/config/
export default defineConfig(({ command }) => ({
  base: command === 'build' ? '/static/frontend/' : '/',
  plugins: [
    vue(),
    vueDevTools(),
    tailwindcss(),
    djangoTemplatePlugin(),
  ],
  build: {
    outDir: path.resolve(__dirname, '../backend/static/frontend'), // 打包到 Django static
    emptyOutDir: true,
  },
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    },
  },
}))
