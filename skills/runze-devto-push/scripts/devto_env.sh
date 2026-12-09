#!/usr/bin/env bash
# 取 dev.to 密钥并导出为 DEVTO_KEY。优先级：环境变量 → 技能目录 .env → 加密凭据库 ~/.daokedao-vault。
# 用法： source scripts/devto_env.sh   （不回显密钥）
set -euo pipefail
if [ -z "${DEVTO_KEY:-}" ]; then
  if [ -f "$(dirname "$0")/../.env" ]; then
    set -a; . "$(dirname "$0")/../.env"; set +a
  fi
fi
if [ -z "${DEVTO_KEY:-}" ]; then
  if [ -x "$HOME/.daokedao-vault/cred" ]; then
    DEVTO_KEY="$(bash "$HOME/.daokedao-vault/cred" devto)"
    export DEVTO_KEY
  fi
fi
if [ -z "${DEVTO_KEY:-}" ]; then echo "没有可用 dev.to 密钥" >&2; exit 1; fi
echo "dev.to 密钥已就绪（长度 ${#DEVTO_KEY}）"
