#!/usr/bin/env bash
# PreToolUse フック（Read|Edit|Write）: .env 系ファイルへのアクセスを拒否する。
# 開発ポリシー「.env は読まない・書かない」をプロンプト任せにせずツールレベルで強制する。
# テンプレート（.env.example 等）は許可する。
set -u
input=$(cat)

# tool_input.file_path を抽出（見つからなければ対象外として許可）
path=$(printf '%s' "$input" | sed -n 's/.*"file_path"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -n 1)
[ -z "$path" ] && exit 0

base=$(basename "$path")
case "$base" in
  .env.example|.env.sample|.env.template|.env.dist)
    exit 0
    ;;
  .env|.env.*)
    echo "ブロック: '$path' へのアクセスは禁止です（開発ポリシー: .env は読まない・書かない。テンプレートは .env.example を使う）" >&2
    exit 2
    ;;
esac
exit 0
