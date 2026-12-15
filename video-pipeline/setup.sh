#!/bin/bash
# One-time setup on a fresh machine. Run from video-pipeline/.
set -e
pip install --break-system-packages -q bpy kokoro-onnx soundfile cairocffi numpy pillow
mkdir -p models
[ -s models/kokoro.onnx ] || curl -sL -o models/kokoro.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
[ -s models/voices.bin ] || curl -sL -o models/voices.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
if ! fc-list | grep -qi "Archivo Black"; then
  mkdir -p ~/.fonts && curl -sL -o ~/.fonts/ArchivoBlack-Regular.ttf https://github.com/google/fonts/raw/main/ofl/archivoblack/ArchivoBlack-Regular.ttf && fc-cache -f >/dev/null 2>&1 || true
  fc-list | grep -qi "Archivo Black" || echo "WARNING: Archivo Black font missing; captions will use a default bold font"
fi
python3 -c "import bpy, kokoro_onnx, cairocffi; print('setup ok, blender', bpy.app.version_string)"
