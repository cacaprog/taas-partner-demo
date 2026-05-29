#!/usr/bin/env bash
# Bootstrap the full directory structure for a new Design Partner case.

set -euo pipefail

CASE_ID="${1:-}"

if [[ -z "$CASE_ID" ]]; then
  echo "[ERROR] Usage: bash scripts/new-case.sh <case-id>"
  echo "        Example: bash scripts/new-case.sh dp-pet-001"
  exit 1
fi

CASE_DIR="cases/$CASE_ID"

if [[ -d "$CASE_DIR" && "$(ls -A "$CASE_DIR" 2>/dev/null)" ]]; then
  echo "[ERROR] Case directory already exists and is not empty: $CASE_DIR"
  exit 1
fi

mkdir -p \
  "$CASE_DIR/spec" \
  "$CASE_DIR/data/raw" \
  "$CASE_DIR/data/interim" \
  "$CASE_DIR/data/processed" \
  "$CASE_DIR/notebooks" \
  "$CASE_DIR/src" \
  "$CASE_DIR/models" \
  "$CASE_DIR/outputs" \
  "$CASE_DIR/qa" \
  "$CASE_DIR/feedback"

# Create input-contract.md template
cat > "$CASE_DIR/spec/input-contract.md" << 'TEMPLATE'
# Input Contract — {CASE_ID}

Data de preenchimento: {DATE}
Preenchido por: Cairo Cananéa

## Fontes declaradas vs. recebidas

| Fonte | Formato esperado | Recebida? | Qualidade | Notas |
|-------|-----------------|-----------|-----------|-------|
| Pedidos | CSV | ❌ | — | — |
| ESP events | CSV | ❌ | — | — |

## Campos críticos verificados

| Campo | Presente? | % preenchido | Threshold mínimo | Aprovado? |
|-------|-----------|-------------|------------------|-----------|
| customer_id | ❌ | —% | 60% | ❌ |
| order_date | ❌ | —% | 99% | ❌ |
| gmv | ❌ | —% | 98% | ❌ |
| channel_source | ❌ | —% | 70% | ❌ |

## Decisão de viabilidade

[ ] APROVADO — tasks principais podem iniciar
[ ] APROVADO COM RESSALVAS — iniciar com {ajuste necessário}
[ ] BLOQUEADO — requisito crítico ausente: {detalhe}
TEMPLATE

echo "[OK] Case $CASE_ID bootstrapped at $CASE_DIR/"
