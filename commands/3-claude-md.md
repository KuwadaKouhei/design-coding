---
description: STEP3 CLAUDE.md生成｜設計完了後・実装着手前にプロジェクトルートの CLAUDE.md と AGENTS.md（同一内容・Codex等向け）を生成。各設計ドキュメントの説明と「実装はドキュメントに沿う」「修正時はドキュメントも一緒に更新する」ルールを記述する。設計(STEP2)の後に実行
---

> **STEP3 / 全7フェーズ**　前提: 設計成果物（`docs/DESIGN.md` ほか／STEP2完了）　｜　現在地確認: `/status`

担当ペルソナは `claude-md-author`（CLAUDE.md 作成担当）。原則 `Agent` ツールでこのサブエージェントに委譲する。
サブエージェントへ委譲できない環境の場合のみ、その役割を引き受けて `claude-md-generation` スキルを起動する。

次の手順で進める:

1. `docs/` 配下の設計成果物（REQUIREMENTS / FEASIBILITY / philosophy/* / GIT_CONVENTIONS / TECH_STACK /
   DESIGN / DATABASE / DIRECTORY_STRUCTURE / TASKS）の有無を確認する
2. 各ドキュメント冒頭を読み、役割と参照タイミングを1行で要約する
3. プロジェクトルートに `CLAUDE.md` を生成する（既存があれば上書きせず索引・ルールの節を更新し手書き記述は保持）:
   - **ドキュメント体系の表**（実在するドキュメントの説明・参照タイミング）
   - **実装の原則**: 実装はドキュメントに沿って行う／食い違いは確認する
   - **変更時のルール**: コードを変更したら関連ドキュメントも一緒に更新し整合を保つ／仕様変更は先にドキュメントを直す
   - Git運用（GIT_CONVENTIONS）・テスト（TEST_PHILOSOPHY）・言語などの基本ルールへの参照
4. 同一内容で `AGENTS.md` もプロジェクトルートに生成する（Codex 等 AGENTS.md を読むエージェント向け。
   既存があれば同様にマージ。以降は CLAUDE.md を正とし、両ファイルを同時に更新する）
5. （GitHub でPR運用する場合）`.github/PULL_REQUEST_TEMPLATE.md` が無ければ生成する
   （`/6-review` がPR本文に書く「タスク概要・対応する受け入れ条件・レビュー結果サマリ・テスト結果」の
   構成。既存があれば上書きしない）
6. 人間のレビューを受ける
7. （Gitを使う場合）**1フェーズ＝1コミット**。このフェーズで作成・更新した ルートの `CLAUDE.md`・`AGENTS.md`
   （と `.github/PULL_REQUEST_TEMPLATE.md`）を
   まとめて1コミットする（メッセージは `docs/GIT_CONVENTIONS.md` 準拠。例 `docs: ルートCLAUDE.md/AGENTS.mdを追加`）

---
- 完了の目印: ルートの `CLAUDE.md` と `AGENTS.md`（＋PR運用時は `.github/PULL_REQUEST_TEMPLATE.md`）
- ▶ 次: `/4-implement`（実装フェーズ）
- 現在地確認: `/status` ／ 次へ自動で進む: `/next`
