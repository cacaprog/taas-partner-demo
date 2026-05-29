#!/usr/bin/env bash
# Verify all required tools and Python packages are available.

set -euo pipefail

MISSING=0

check() {
  local label="$1"
  local cmd="$2"
  if eval "$cmd" &>/dev/null; then
    echo "[OK] $label"
  else
    echo "[MISSING] $label: $3"
    MISSING=$((MISSING + 1))
  fi
}

check "python3 >= 3.11" 'python3 -c "import sys; assert sys.version_info >= (3,11)"' \
  "brew install python@3.11 or see python.org"
check "pandoc" "pandoc --version" \
  "brew install pandoc or apt install pandoc"
check "git" "git --version" \
  "brew install git or apt install git"
check "uv (or pip)" "uv --version || pip3 --version" \
  "pip install uv"

echo ""
echo "--- Python packages ---"

PY_PKGS=(
  "pandas:pandas"
  "numpy:numpy"
  "scikit-learn:sklearn"
  "lightgbm:lightgbm"
  "feature_engine:feature_engine"
  "joblib:joblib"
  "pandera:pandera"
  "plotly:plotly"
  "matplotlib:matplotlib"
  "pyyaml:yaml"
  "polars:polars"
  "scipy:scipy"
  "faker:faker"
)

for pair in "${PY_PKGS[@]}"; do
  pkg="${pair%%:*}"
  import_name="${pair##*:}"
  check "$pkg" "python3 -c 'import $import_name'" \
    "pip install $pkg"
done

echo ""
if [[ $MISSING -eq 0 ]]; then
  echo "[OK] All prerequisites met."
  exit 0
else
  echo "[WARN] $MISSING prerequisite(s) missing. Install them and re-run."
  exit 1
fi
