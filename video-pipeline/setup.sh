#!/bin/bash
# One-time setup on a fresh machine. Run from video-pipeline/.
set -e
pip install --break-system-packages -q bpy kokoro-onnx soundfile cairocffi numpy pillow
mkdir -p models
[ -s models/kokoro.onnx ] || curl -fsL -o models/kokoro.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx || { rm -f models/kokoro.onnx; echo "NOTE: voice model download blocked -> the basic voice will be used"; }
[ -s models/voices.bin ] || curl -fsL -o models/voices.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin || rm -f models/voices.bin
if ! fc-list | grep -qi "Archivo Black"; then
  mkdir -p ~/.fonts && curl -sL -o ~/.fonts/ArchivoBlack-Regular.ttf https://github.com/google/fonts/raw/main/ofl/archivoblack/ArchivoBlack-Regular.ttf && fc-cache -f >/dev/null 2>&1 || true
  fc-list | grep -qi "Archivo Black" || echo "WARNING: Archivo Black font missing; captions will use a default bold font"
fi
python3 -c "import bpy, cairocffi; print('setup ok, blender', bpy.app.version_string)"
[ -s models/kokoro.onnx ] && [ -s models/voices.bin ] && echo "voice: Kokoro (natural)" || echo "voice: basic (eSpeak) - natural voice model could not be downloaded"
