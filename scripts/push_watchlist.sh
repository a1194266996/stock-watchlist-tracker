#!/usr/bin/env bash
set -euo pipefail

cd /data/work/stock-watchlist-tracker

source "$HOME/miniconda3/etc/profile.d/conda.sh"
conda activate myenv

stock-watch collect --interval 30m
stock-watch send --interval 30m
