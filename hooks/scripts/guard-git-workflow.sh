#!/usr/bin/env bash
# PreToolUse フック（Bash）: Git運用（GIT_CONVENTIONS）のガードレール。
# - AI によるマージ（gh pr merge / main・master 上での git merge）を拒否する
# - main・master への直接コミットは確認（ask）にする
#   （ドキュメント作成フェーズ等の例外コミットは人間の承認で通す）
# 注: コマンド文字列の簡易パターン照合のため、まれに誤検知があり得る。
#     その場合は確認ダイアログで判断するか、人間がコマンドを実行する。
set -u
input=$(cat)

# tool_input.command を抽出（抽出できなければ入力全体を対象に照合）
cmd=$(printf '%s' "$input" | sed -n 's/.*"command"[[:space:]]*:[[:space:]]*"\(.*\)".*/\1/p' | head -n 1)
[ -z "$cmd" ] && cmd="$input"

# /auto-pilot 実行中はプロジェクト直下にマーカーファイルが置かれる。
# その間は merge-approver の承認を前提に gh pr merge と main 上の docs 更新コミットを許可する
# （マーカーは /auto-pilot が開始時に作成し、終了時に必ず削除する）
autopilot=0
[ -f ".claude/design-coding-autopilot" ] && autopilot=1

# AI による PR マージは拒否（/auto-pilot 実行中を除き、マージは人間が行う）
if printf '%s' "$cmd" | grep -Eq 'gh[[:space:]]+pr[[:space:]]+merge'; then
  [ "$autopilot" -eq 1 ] && exit 0
  echo "ブロック: PR のマージは人間が行います（GIT_CONVENTIONS: AI はマージしない。/auto-pilot 実行中のみ許可）" >&2
  exit 2
fi

branch=$(git rev-parse --abbrev-ref HEAD 2>/dev/null || true)
if [ "$branch" = "main" ] || [ "$branch" = "master" ]; then
  # main/master 上でのマージを拒否
  if printf '%s' "$cmd" | grep -Eq '(^|[^[:alnum:]])git[[:space:]]+merge([[:space:]]|$)'; then
    echo "ブロック: $branch へのマージは人間が行います（GIT_CONVENTIONS: AI はマージしない）" >&2
    exit 2
  fi
  # main/master への直接コミットは確認（ask）にする
  if printf '%s' "$cmd" | grep -Eq '(^|[^[:alnum:]])git[[:space:]]+commit([[:space:]]|$)'; then
    [ "$autopilot" -eq 1 ] && exit 0  # 自動運転中は docs 更新コミット（TASKS.md 状態等）を許可
    cat <<JSON
{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"ask","permissionDecisionReason":"$branch への直接コミットです。ドキュメント作成フェーズ（STEP1〜3）や docs/TASKS.md 状態更新などの例外コミット（GIT_CONVENTIONS 参照）の場合のみ承認してください。"}}
JSON
    exit 0
  fi
fi
exit 0
