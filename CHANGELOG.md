# Changelog

このプラグインの変更履歴。プラグインに変更を加えたら `.claude-plugin/plugin.json` の
`version` を上げ、本ファイルに追記する（[Keep a Changelog](https://keepachangelog.com/ja/) 準拠・[SemVer](https://semver.org/lang/ja/)）。

## [1.4.1] - 2026-07-30

### Fixed
- Codex が受理しない `hooks` フィールドを `.codex-plugin/plugin.json` から削除し、必須の
  `interface` メタデータ（表示名・説明・カテゴリ・能力・初期プロンプト）を追加
- Codex マーケットプレイスの `policy.authentication` を追加
- 整合性チェックで Codex 非対応フィールド、UI メタデータ、SemVer、マーケットプレイスポリシーを検証
- README のフック互換性に関する誤記を修正。`hooks/` は Claude Code 専用であり、Codex では
  スキル内ルールと承認境界を使うことを明記
- 実装・テスト・進捗判定・README生成スキルで `AGENTS.md` を `CLAUDE.md` と同等に参照

## [1.4.0] - 2026-07-14

### Added
- **Codex 対応**: Codex 用プラグインマニフェスト（`.codex-plugin/plugin.json`）と
  マーケットプレイス（`.agents/plugins/marketplace.json`）を同梱。スキルは
  Claude Code と共通の実体を参照する
- `design-coding-workflow` スキル: スラッシュコマンドが使えない環境（Codex 等）向けの
  ワークフロー入口。依頼を番号付きフェーズの各スキルへ振り分け、ペルソナ定義（`agents/*.md`）を
  ロールとして引き受ける
- 整合性チェックに Codex マニフェストの検証を追加（必須キー・Claude 側との name/version 同期・
  参照パスの実在・マーケットプレイスのエントリ対応）

### Changed
- STEP3（`/3-claude-md`）が `CLAUDE.md` に加えて **同一内容の `AGENTS.md`** も生成するように変更
  （Codex 等 AGENTS.md を読むエージェント向け。以降は両ファイルを同時更新する運用）
- README に Codex の導入手順と Claude Code ↔ Codex の対応表を追加

## [1.3.0] - 2026-07-14

### Added
- フェーズ別モデルルーティング: 全16エージェントのフロントマターに `model:` を追加。
  思考系（要件定義・設計）とレビュー・監査・実装は `opus`、定型作業
  （test-engineer / claude-md-author / readme-author）は `sonnet` を既定とする
- 思考系コマンド（`/1-requirements`・`/2-design`・`/2a`〜`/2e`）にモデル選択ステップを追加。
  フェーズ開始時に `AskUserQuestion` で `fable`（最高品質）／`opus`／セッションのモデル から
  1回だけ選択し、`Agent` ツールの `model` パラメータで委譲時に指定する（`/2-design` は通しで1回）
- README に「モデルの使い分け」セクションとペルソナ表のモデル列を追加

### Changed
- コマンド定義の委譲を原則化: 「サブエージェントに委譲するか、役割を引き受けて進める」を
  「原則委譲し、委譲できない環境の場合のみ役割を引き受ける」に変更（モデルの使い分けは
  サブエージェントへの委譲時に効くため）

## [1.2.0] - 2026-07-03

### Added
- プラグイン整合性チェック（`scripts/validate_plugin.py` ＋ GitHub Actions）。相互参照切れ・
  フェーズ数の表記ゆれ・無効な frontmatter フィールドを CI で機械検証（#31）
- SessionStart フックでワークフロー現在地（次フェーズ・タスク進捗）をセッション開始時に自動表示（#32）
- `/auto-pilot` コマンド: 実装→PR→`merge-approver`（独立エージェント）確認→自動マージ の
  自動運転モード。マーカーファイルがある間だけ同梱フックがマージを許可（#35）
- `merge-approver` ペルソナ（自動運転時のマージ最終ゲート）（#35）
- `/3-claude-md` で `.github/PULL_REQUEST_TEMPLATE.md` を生成（#34）

### Changed
- レビュー結果をタスク単位の `docs/reviews/REVIEW-<タスクID>.md` に変更（履歴を保持）（#33）

## [1.1.0] - 2026-07-03

### Fixed
- CLAUDE.md生成の索引に `DIRECTORY_STRUCTURE.md` / `TASKS.md` と STEP7 を反映（#5）
- `/2c-db-design` の次ステップ誘導を `/2d` → `/2e` 経由に修正（#6）
- docs コミットの main 直コミット例外を明文化し、TASKS.md 状態更新の矛盾を解消（#7）
- フェーズ総数の表記を「全7フェーズ」に統一（#8）
- `/2-design` の description に ⑤ディレクトリ構造・⑥タスク分解を反映（#9）
- SKILL.md の `tools:` を有効なフィールド `allowed-tools:` に修正（#10）
- software-architect に Git運用ヒアリングの手順を追加（#11）

### Security
- Web取得コンテンツをデータとして扱う（プロンプトインジェクション対策）注意書きを追加（#14）
- レビュー系ペルソナの Bash 使用を読み取り目的に限定する記述を追加（#15）
- hooks による `.env` アクセス拒否・main直コミット確認・AIマージ拒否の強制を追加（#16）
- push / PR作成前のユーザー確認手順を明記（#17）

### Added
- MIT License の LICENSE ファイル（#12）
- CHANGELOG.md と バージョン更新規律（#13）

## [1.0.0] - 2026-06-19

- 初版リリース（要件定義→設計→CLAUDE.md生成→実装→テスト→レビュー→README整備の
  番号付きワークフロー、コマンド14・スキル15・ペルソナ15、マーケットプレイス配布対応）
