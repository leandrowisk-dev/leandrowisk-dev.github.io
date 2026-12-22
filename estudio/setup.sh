#!/usr/bin/env bash
# Prepara o ambiente de nuvem para o estúdio: baixa os dados da base humana
# (MakeHuman, CC0) e instala o Blender como módulo Python (bpy). Idempotente.
set -euo pipefail

BPY_VERSION="${BPY_VERSION:-5.3.1}"

RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

# ---------------------------------------------------------------------------
# 1. Dados da base humana (MakeHuman/MPFB2, assets CC0): malha base, alvos de
#    anatomia, rig Mixamo e pesos. Só DADOS são usados; o código do MPFB não roda.
# ---------------------------------------------------------------------------
MPFB_COMMIT="30c159e4632ce72a6c0c6ec9650987cf432608cc"
DADOS="$RAIZ/estudio/vendor/mpfb-data"
if [ ! -f "$DADOS/.commit" ] || [ "$(cat "$DADOS/.commit")" != "$MPFB_COMMIT" ]; then
  echo "[estudio] Baixando dados da base humana (MakeHuman CC0, ~45 MB)..."
  TMP="$(mktemp -d)"
  git clone -q --filter=blob:none --no-checkout https://github.com/makehumancommunity/mpfb2.git "$TMP/mpfb2"
  git -C "$TMP/mpfb2" sparse-checkout set --no-cone \
    /LICENSE.ASSETS.md /src/mpfb/data/3dobjs/ /src/mpfb/data/targets/ /src/mpfb/data/rigs/standard/
  git -C "$TMP/mpfb2" checkout -q "$MPFB_COMMIT"
  rm -rf "$DADOS" && mkdir -p "$DADOS"
  cp -r "$TMP/mpfb2/src/mpfb/data/3dobjs" "$TMP/mpfb2/src/mpfb/data/targets" "$DADOS/"
  mkdir -p "$DADOS/rigs" && cp -r "$TMP/mpfb2/src/mpfb/data/rigs/standard" "$DADOS/rigs/"
  cp "$TMP/mpfb2/LICENSE.ASSETS.md" "$DADOS/"
  echo "$MPFB_COMMIT" > "$DADOS/.commit"
  rm -rf "$TMP"
  echo "[estudio] Dados da base humana em estudio/vendor/mpfb-data"
fi

# Peça rígida por campo de distância (estudio/volume.py): marching cubes
python3 -c "import skimage" >/dev/null 2>&1 || pip install --quiet --break-system-packages scikit-image 2>/dev/null || pip install --quiet scikit-image

# ---------------------------------------------------------------------------
# 2. Blender como módulo Python (bpy)
# ---------------------------------------------------------------------------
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
