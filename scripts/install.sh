#!/usr/bin/env bash
set -euo pipefail

if (( $# < 1 || $# > 2 )); then
  echo "用法: $0 {codex|claude|copilot|agents} [技能根目录]" >&2
  exit 2
fi

case "$1" in
  codex) default_root="${CODEX_HOME:-$HOME/.codex}/skills" ;;
  claude) default_root="$HOME/.claude/skills" ;;
  copilot) default_root="$HOME/.copilot/skills" ;;
  agents) default_root="$HOME/.agents/skills" ;;
  *) echo "不支持的客户端: $1" >&2; exit 2 ;;
esac

source_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/honghuo-skill"
target_root="${2:-$default_root}"
target_dir="$target_root/honghuo-skill"
mkdir -p "$target_root"
if ! mkdir "$target_dir"; then
  echo "无法创建技能目录: $target_dir" >&2
  exit 1
fi
cp -R "$source_dir/." "$target_dir/"
printf '已安装到 %s\n' "$target_dir"
