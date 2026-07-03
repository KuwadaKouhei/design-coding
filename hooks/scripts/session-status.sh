#!/usr/bin/env bash
# SessionStart フック: 本ワークフローを導入済みのプロジェクトで、セッション開始時に
# 現在地（次にやるフェーズ）を1行表示する。/status を打たなくても次の一手が分かる。
# ワークフロー成果物（docs/）が無いプロジェクトでは何も出力しない。
set -u

# ワークフローの成果物がひとつも無ければ対象外として沈黙する
[ -f docs/REQUIREMENTS.md ] || [ -f docs/TASKS.md ] || [ -f docs/DESIGN.md ] || exit 0

missing() { [ ! -f "$1" ]; }

next=""
if missing docs/REQUIREMENTS.md; then
  next="/1-requirements（要件定義）"
elif missing docs/FEASIBILITY.md; then
  next="/2a-feasibility（実現可能性調査）"
elif missing docs/philosophy/PLAN_PHILOSOPHY.md || missing docs/philosophy/CODING_PHILOSOPHY.md \
  || missing docs/philosophy/TEST_PHILOSOPHY.md || missing docs/GIT_CONVENTIONS.md; then
  next="/2-design（①思想＋Git運用から）"
elif missing docs/TECH_STACK.md; then
  next="/2b-tech-stack（技術選定）"
elif missing docs/DESIGN.md; then
  next="/2-design（③アーキ設計から）"
elif missing docs/DIRECTORY_STRUCTURE.md; then
  next="/2d-directory-structure（ディレクトリ構造設計）"
elif missing docs/TASKS.md; then
  next="/2e-tasks（タスク分解）"
elif missing CLAUDE.md; then
  next="/3-claude-md（CLAUDE.md生成）"
else
  # 実装フェーズ: TASKS.md のタスク行（| T01 ...）から進捗を数える
  total=$(grep -cE '^\|[[:space:]]*T[0-9]+' docs/TASKS.md 2>/dev/null || true)
  merged=$(grep -E '^\|[[:space:]]*T[0-9]+' docs/TASKS.md 2>/dev/null | grep -c '✅' || true)
  total=${total:-0}
  merged=${merged:-0}
  if [ "$total" -gt 0 ] && [ "$merged" -lt "$total" ]; then
    next="/4-implement（タスク ${merged}/${total} マージ済み・残 $((total - merged))）"
  elif missing README.md; then
    next="/7-readme（README整備）"
  else
    next="全フェーズ完了。次のイテレーションへ"
  fi
fi

echo "[design-coding] ワークフロー現在地 → 次: ${next}　（詳細: /status ／ 自動で進む: /next）"
exit 0
