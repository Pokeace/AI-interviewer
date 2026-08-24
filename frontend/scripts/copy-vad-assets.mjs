import { copyFile, mkdir, readdir } from 'node:fs/promises'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const frontendDir = join(dirname(fileURLToPath(import.meta.url)), '..')
const outputDir = join(frontendDir, 'public', 'vad')
const vadDistDir = join(frontendDir, 'node_modules', '@ricky0123', 'vad-web', 'dist')
const ortDistDir = join(frontendDir, 'node_modules', 'onnxruntime-web', 'dist')

await mkdir(outputDir, { recursive: true })

for (const filename of [
  'vad.worklet.bundle.min.js',
  'silero_vad_legacy.onnx',
  'silero_vad_v5.onnx',
]) {
  await copyFile(join(vadDistDir, filename), join(outputDir, filename))
}

const ortAssets = (await readdir(ortDistDir)).filter(
  (filename) => filename.startsWith('ort-wasm-') && /\.(mjs|wasm)$/.test(filename),
)

await Promise.all(
  ortAssets.map((filename) => copyFile(join(ortDistDir, filename), join(outputDir, filename))),
)

console.log(`Copied ${ortAssets.length + 3} VAD assets to public/vad`)
