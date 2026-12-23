#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
python -I evidencias/B5_preparar_analizar.py
python -I evidencias/B6_generar_figuras.py
