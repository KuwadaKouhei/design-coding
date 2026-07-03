# Changelog

このプラグインの変更履歴。プラグインに変更を加えたら `.claude-plugin/plugin.json` の
`version` を上げ、本ファイルに追記する（[Keep a Changelog](https://keepachangelog.com/ja/) 準拠・[SemVer](https://semver.org/lang/ja/)）。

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
