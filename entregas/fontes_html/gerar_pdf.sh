#!/bin/sh
# Gera o PDF de uma entrega a partir do HTML, usando o Google Chrome sem janela (macOS).
# Uso: sh gerar_pdf.sh 03_metodologia.html ../03_metodologia/Entrega3_Preparacao_e_Metodologia.pdf
cd "$(dirname "$0")"
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu \
  --no-pdf-header-footer --print-to-pdf="$2" "file://$PWD/$1"
