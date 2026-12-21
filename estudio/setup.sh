#!/usr/bin/env bash
# Prepara o ambiente de nuvem para o estúdio: instala o Blender como módulo Python (bpy).
# Idempotente: se o bpy já importa, não faz nada.
set -euo pipefail

BPY_VERSION="${BPY_VERSION:-5.3.1}"

if python3 -c "import bpy" >/dev/null 2>&1; then
  echo "[estudio] Blender (bpy) já disponível: $(python3 -c 'import bpy; print(bpy.app.version_string)' 2>/dev/null)"
  exit 0
fi

PYVER="$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"
echo "[estudio] Instalando bpy==${BPY_VERSION} para Python ${PYVER} (download de ~430 MB)..."

# O pacote bpy do PyPI só existe para uma versão de Python por release
# (bpy 5.x -> Python 3.13). Se falhar, avisa em vez de quebrar a sessão.
if pip install --quiet --break-system-packages "bpy==${BPY_VERSION}" 2>/dev/null \
   || pip install --quiet "bpy==${BPY_VERSION}"; then
  echo "[estudio] OK: $(python3 -c 'import bpy; print("Blender", bpy.app.version_string)' 2>/dev/null)"
else
  echo "[estudio] ERRO: não foi possível instalar bpy==${BPY_VERSION} para Python ${PYVER}." >&2
  echo "[estudio] Verifique em https://pypi.org/project/bpy/ qual versão casa com este Python." >&2
  exit 1
fi
