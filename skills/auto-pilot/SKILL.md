---
name: auto-pilot
description: 実装フェーズの残タスクを 実装→テスト→レビュー→PR→マージ承認エージェントの確認→自動マージ で連続消化するスキル。人間の確認回数を最小化しつつ、マージ品質は merge-approver（独立レビュー）と Blocker 0 ゲートで担保する。Use when the user explicitly runs /auto-pilot to autonomously implement, review, and merge the remaining tasks in docs/TASKS.md. 迷う判定・思想からの逸脱・要件変更が必要な場合は停止して人間へ引き継ぐ。
---

# 自動運転（Auto Pilot）

## Overview

通常の実装イテレーション（`/4-implement` → `/5-test` → `/6-review` → PR → **人間がマージ**）の
「人間による確認・マージ」を、`merge-approver`（マージ承認エージェント）による**独立レビュー**へ
置き換え、`docs/TASKS.md` の残タスクを連続で消化する。人間の確認回数を限りなく減らすためのモード。

品質の担保は次の3層で行う:

1. `/6-review` 相当の4ペルソナレビュー（**Blocker 0** が PR 提出の条件）
2. `merge-approver` による**実装文脈と独立**の最終確認（承認しない限りマージしない）
3. **迷ったら止まる**（承認保留・思想からの逸脱・要件変更は人間へ引き継ぐ）

## When to Use

- `docs/TASKS.md` が確定済みで、残タスクを一気に消化したいとき（ユーザーが `/auto-pilot` を明示実行）
- 各タスクの設計・受け入れ条件が明確で、判断の余地が小さいとき

**使わない場面**: 設計が未確定・受け入れ条件が曖昧なタスクが残っているとき、本番環境に直結する
リリース作業。人間のマージ判断を挟みたいときは従来フロー（`/4-implement`→`/5-test`→`/6-review`）を使う。

**前提**: `docs/TASKS.md`・ルート `CLAUDE.md`・GitHub リモート・gh CLI（認証済み）が揃っていること。

## Process

### 0. 開始宣言とマーカー作成

- 残タスク数と「PR の確認・マージを AI（`merge-approver` の承認ゲート付き）が行う」ことをユーザーに伝える
- マーカーファイル `.claude/design-coding-autopilot` を作成する。同梱フック（guard-git-workflow.sh）は
  このマーカーがある間だけ `gh pr merge` と `main` 上の docs 更新コミットを許可する
- マーカーが `.gitignore` で除外されていなければ追記する（コミットしない）

### 1. タスクを1つ実装する（/4-implement 相当）

- `docs/TASKS.md` の次の未完了タスク（依存充足）を選び、`main` を最新化して推奨ブランチ名で
  ブランチを切り、CODING_PHILOSOPHY・DESIGN・DIRECTORY_STRUCTURE に準拠して実装する

### 2. テストする（/5-test 相当）

- TEST_PHILOSOPHY に沿ってテストを書き、全パスを確認する

### 3. レビューし PR を出す（/6-review 相当）

- 4ペルソナ（code-reviewer / security-auditor / web-performance-auditor / philosophy-compliance-reviewer）を
  並行起動し、指摘を `docs/reviews/REVIEW-<タスクID>.md` にまとめる。Blocker があれば是正して再レビュー
- **Blocker 0** になったら push → `gh pr create`（自動運転中のため push 前の個別確認は省略する。
  この省略はユーザーが `/auto-pilot` を明示実行したことによる包括承認に基づく）

### 4. merge-approver による独立確認

- `Agent` ツールで `merge-approver` サブエージェントを起動し、PR番号・タスクID・関連ドキュメントの
  パスを渡す。実装した文脈を持たない独立のコンテキストで最終確認させる
- 判定は3値: **承認 / 差し戻し（理由・修正指示付き） / 要人間判断**

### 5. 判定に従う

- **承認** → `gh pr merge <番号> --merge` でマージ → `main` を最新化 → `docs/TASKS.md` の状態を ✅ に
  更新（docs のみの例外コミット）→ 手順1へ戻る
- **差し戻し** → 修正指示に沿って是正し、手順2〜4を再実行する。**同一タスクで3回差し戻されたら停止**して
  人間へ引き継ぐ
- **要人間判断** → PR を残したまま停止し、理由と判断材料を報告する

### 6. 終了処理（必ず実行する）

- 全タスク完了・停止・エラーのいずれでも、マーカーファイル `.claude/design-coding-autopilot` を
  **必ず削除**する（残すと以後のセッションでもマージが許可されたままになる）
- 消化したタスク・マージした PR・差し戻しの履歴・残課題を日本語でまとめて報告する

## Common Rationalizations

| 言い訳 | 実際 |
|---|---|
| 「approver も自分で兼ねれば速い」 | 実装した本人の文脈では思い込みを見抜けない。独立サブエージェントへの委譲が本スキルの肝。 |
| 「Blocker が微妙だが進めてしまおう」 | 自動運転では迷い＝停止。承認できない理由があるなら差し戻すか人間へ。 |
| 「マーカーの消し忘れくらい平気」 | マーカーが残ると以後のセッションでもマージが素通しになる。終了処理で必ず削除する。 |
| 「ついでに別タスクの修正も入れる」 | 1タスク=1ブランチ=1PR は自動運転でも不変。範囲外の差分は approver が差し戻す。 |
| 「差し戻しが続くが自力で何とかする」 | 3回差し戻しは設計・要件側に問題があるサイン。停止して人間に判断を仰ぐ方が安全で速い。 |

## Red Flags

- ユーザーの明示実行なしに自動運転を開始している
- `merge-approver` を起動せずにマージしている／approver の差し戻しを無視してマージしている
- 差し戻しループが3回を超えても止まらない
- マーカーファイルが終了後も残っている
- `main` 上でコード（docs 以外）を変更している

## Verification

- [ ] 開始時にユーザーへ自動マージの旨を宣言した
- [ ] 各マージは `merge-approver` の「承認」を経ている
- [ ] 各タスクの `docs/reviews/REVIEW-<タスクID>.md` が Blocker 0 で残っている
- [ ] `docs/TASKS.md` の状態が実際のマージ状況と一致している
- [ ] マーカーファイルが削除されている
- [ ] 実行結果（消化タスク・マージPR・残課題）を日本語で報告した

## 次のフェーズ

全タスクが ✅ になったら `/7-readme`（README整備）へ。途中で停止した場合は、報告した理由に応じて
`/4-implement`（是正）や `/1-requirements`（要件見直し）へ戻る。
