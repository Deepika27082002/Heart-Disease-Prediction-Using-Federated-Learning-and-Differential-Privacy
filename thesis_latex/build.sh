#!/usr/bin/env bash
# Compile the LaTeX thesis with tectonic. Tectonic is bundled in the llm-env
# conda environment, so activate it first. Tectonic handles bibtex passes on
# its own, no manual bibtex/biber invocation is required.
set -euo pipefail
SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
cd "${SCRIPT_DIR}"

source /home/tnl3kor/miniconda3/etc/profile.d/conda.sh
conda activate llm-env

tectonic -X compile --keep-logs --keep-intermediates main.tex
echo
echo "Output ready: ${SCRIPT_DIR}/main.pdf"
