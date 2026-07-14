---
name: design-coding-workflow
description: 番号付きワークフロー（要件定義→設計→CLAUDE.md/AGENTS.md生成→実装→テスト→レビュー→README整備）全体の入口スキル。主に Codex など、スラッシュコマンドが使えないエージェント向け。「ワークフローを開始/再開したい」「STEP1（要件定義）から始めたい」「設計フェーズを進めたい」「今どこまで終わった？」「次のフェーズに進んで」といった依頼で発動し、該当フェーズのスキルへ誘導・実行する。Use as the entry point for the numbered design→implementation workflow in agents without slash commands (e.g. Codex); routes each request to the right phase skill in order.
---

# ワークフロー入口（design-coding Workflow Entry）

## Overview

本プラグインのワークフローは、Claude Code では番号付きスラッシュコマンド（`/1-requirements` など）で
フェーズを進める。**Codex などコマンド機構を持たないエージェントでは、本スキルがその代わりの入口**になる。
依頼内容から該当フェーズを判定し、下表の対応するスキルを（必要ならペルソナ定義を読み込んだうえで）実行する。

## When to Use

- スラッシュコマンドが使えない環境（Codex 等）でこのワークフローを開始・再開・続行するとき
- 「STEP◯をやって」「要件定義から」「次のフェーズへ」「現在地を教えて」のような依頼を受けたとき

Claude Code では原則コマンド（`/1-requirements` 〜 `/7-readme`・`/status`・`/next`）を使う。
本スキルはそのフォールバックであり、手順の実体は各フェーズのスキルに委ねる。

## フェーズ → スキル対応表

番号＝実行順。各フェーズの詳細手順は「起動するスキル」に書かれている（本スキルでは重複させない）。

| 順 | フェーズ | 起動するスキル | ペルソナ定義（agents/） | 主な成果物 |
|---|---|---|---|---|
| 1 | 要件定義 | `requirements-definition` | requirements-analyst.md | `docs/REQUIREMENTS.md` |
| 2-⓪ | 実現可能性調査 | `feasibility-study` | feasibility-researcher.md | `docs/FEASIBILITY.md` |
| 2-① | 思想＋Git運用 | `philosophy-definition` | software-architect.md | `docs/philosophy/*.md`, `docs/GIT_CONVENTIONS.md` |
| 2-② | 技術選定 | `technology-selection` | tech-selector.md | `docs/TECH_STACK.md` |
| 2-③ | アーキ設計 | `design-and-architecture` | software-architect.md | `docs/DESIGN.md` |
| 2-④ | DB設計（任意） | `database-design` | database-designer.md | `docs/DATABASE.md` |
| 2-⑤ | ディレクトリ構造 | `directory-structure` | structure-designer.md | `docs/DIRECTORY_STRUCTURE.md` |
| 2-⑥ | タスク分解 | `task-breakdown` | task-planner.md | `docs/TASKS.md` |
| 3 | CLAUDE.md/AGENTS.md生成 | `claude-md-generation` | claude-md-author.md | ルートの `CLAUDE.md`・`AGENTS.md` |
| 4 | 実装 | `implementation` | implementer.md | コード（1機能=1ブランチ=1PR） |
| 5 | テスト | `testing` | test-engineer.md | テスト |
| 6 | レビュー・監査 | `review-and-audit` | code-reviewer.md ほか監査3種 | `docs/reviews/REVIEW-<ID>.md` |
| 7 | README整備 | `readme-generation` | readme-author.md | `README.md` |
| — | 現在地確認／次へ | `workflow-status` | （なし） | 進捗表示・次フェーズへの誘導 |

## Process

### 1. フェーズを判定する

- ユーザーがフェーズを指定していればそれに従う（「STEP2を」「要件定義を」など）。
- 指定が無い・「次へ進んで」「今どこ？」の場合は `workflow-status` スキルで現在地を判定し、
  最初の未完了フェーズを次の一手とする。

### 2. ペルソナ定義を読み込む

Codex には Claude Code のような名前付きサブエージェント機構が無いため、**ペルソナはロール指示として
自分で引き受ける**。本プラグインのインストールディレクトリ直下 `agents/` （本スキルファイルの2階層上）
にある該当ペルソナの Markdown を読み、その役割・行動原則に従って以降を進める。
読めない場合はスキル本文の手順のみで進めてよい（ペルソナは品質を上げる補助であり必須ではない）。

### 3. フェーズのスキルを実行する

対応表のスキルを起動し、その Process・Verification に従う。フェーズ完了時は成果物と次のフェーズを
ユーザーに示す。ドキュメント作成フェーズ（STEP1〜3）は **1フェーズ＝1コミット**、実装フェーズ（STEP4以降）は
**1機能=1ブランチ=1PR・マージは人間**という Git 運用（`docs/GIT_CONVENTIONS.md`）も各スキルの記述どおりに守る。

## Red Flags

- フェーズを飛ばして実装に入ろうとしている（前提成果物が無いまま STEP4 を始めるなど）
- 対応表に無い独自手順で進めている（手順の実体は各フェーズのスキルにある）
- ペルソナ定義が読めないことを理由にフェーズ自体を省略している

## Verification

- [ ] 依頼をフェーズに対応付け、正しいスキルを起動した
- [ ] フェーズの前提成果物（対応表の1つ前までの成果物）を確認した
- [ ] 完了時に成果物と次のフェーズを提示した
