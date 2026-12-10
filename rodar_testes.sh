#!/usr/bin/env bash
# Executa a collection completa em homologação, incluindo operações de escrita.
set -euo pipefail
cd -- "$(dirname -- "$0")"

newman=./node_modules/.bin/newman
if [[ ! -x "$newman" ]]; then
    echo 'Dependências ausentes. Execute npm ci na raiz do projeto.' >&2
    exit 1
fi

mkdir -p relatorios
run_dir=$(mktemp -d relatorios/newman-XXXXXXXX)
echo "Relatório em $run_dir"
"$newman" run JogaJunto_Smoke_Tests.postman_collection.json \
    --timeout-request 15000 -r cli,htmlextra \
    --reporter-htmlextra-skipSensitiveData \
    --reporter-htmlextra-export "$run_dir/relatorio.html"
