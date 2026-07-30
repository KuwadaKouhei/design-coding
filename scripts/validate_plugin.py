#!/usr/bin/env python3
"""design-coding プラグインの整合性チェック。

CI（.github/workflows/validate.yml）とローカル（python3 scripts/validate_plugin.py）で実行する。
過去に発生した「フェーズ追加時の更新漏れ」（コマンド/スキル/エージェント間の参照切れ・
フェーズ総数の表記ゆれ・無効な frontmatter フィールド）を機械的に検出する。
"""
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
errors = []


def err(msg):
    errors.append(msg)


def read(path):
    return path.read_text(encoding="utf-8")


def frontmatter(path):
    """--- で囲まれた frontmatter を dict で返す（単純な key: value のみ対応）。"""
    text = read(path)
    m = re.match(r"^---\r?\n(.*?)\r?\n---(\r?\n|$)", text, re.S)
    if not m:
        return None, text
    fm = {}
    for line in m.group(1).splitlines():
        if not line or line[0] in " \t#":
            continue
        if ":" in line:
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip()
    return fm, text


# ---- 1. JSON ファイルの妥当性 ----
parsed = {}
for rel in (
    ".claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
    ".codex-plugin/plugin.json",
    ".agents/plugins/marketplace.json",
    "hooks/hooks.json",
):
    p = ROOT / rel
    if not p.exists():
        err(f"{rel}: ファイルが存在しない")
        continue
    try:
        parsed[rel] = json.loads(read(p))
    except json.JSONDecodeError as e:
        err(f"{rel}: JSON が不正 ({e})")

plugin = parsed.get(".claude-plugin/plugin.json", {})
for key in ("name", "version", "description"):
    if not plugin.get(key):
        err(f"plugin.json: 必須キー '{key}' が無い")

# Codex 用マニフェスト（.codex-plugin/plugin.json）: Codex ingestion contract の主要項目
codex = parsed.get(".codex-plugin/plugin.json", {})
codex_allowed_keys = {
    "id", "name", "version", "description", "skills", "apps", "mcpServers",
    "interface", "author", "homepage", "repository", "license", "keywords",
}
for key in sorted(set(codex) - codex_allowed_keys):
    err(f".codex-plugin/plugin.json: Codex 非対応フィールド '{key}' がある")
for key in ("name", "version", "description", "author", "interface"):
    if not codex.get(key):
        err(f".codex-plugin/plugin.json: 必須キー '{key}' が無い")
if codex.get("version") and not re.fullmatch(
    r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?"
    r"(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?",
    codex["version"],
):
    err(".codex-plugin/plugin.json: version が SemVer 形式ではない")
if isinstance(codex.get("author"), dict) and not codex["author"].get("name"):
    err(".codex-plugin/plugin.json: author.name が無い")
if plugin.get("name") and codex.get("name") and plugin["name"] != codex["name"]:
    err(f"plugin.json: name が不一致（claude={plugin['name']} / codex={codex['name']}）")
if plugin.get("version") and codex.get("version") and plugin["version"] != codex["version"]:
    err(f"plugin.json: version が不一致（claude={plugin['version']} / codex={codex['version']}）。両マニフェストを同時に上げる")
for key in ("skills",):
    val = codex.get(key)
    if isinstance(val, str):
        rel_path = val[2:] if val.startswith("./") else val
        if not (ROOT / rel_path).exists():
            err(f".codex-plugin/plugin.json: '{key}' が参照する {val} が存在しない")

interface = codex.get("interface", {})
if isinstance(interface, dict):
    for key in (
        "displayName", "shortDescription", "longDescription", "developerName",
        "category", "capabilities", "defaultPrompt",
    ):
        if not interface.get(key):
            err(f".codex-plugin/plugin.json: interface.{key} が無い")
    capabilities = interface.get("capabilities")
    if capabilities is not None and (
        not isinstance(capabilities, list)
        or not all(isinstance(value, str) and value.strip() for value in capabilities)
    ):
        err(".codex-plugin/plugin.json: interface.capabilities は空でない文字列の配列にする")
    prompts = interface.get("defaultPrompt")
    if isinstance(prompts, list) and (
        len(prompts) > 3
        or any(len(prompt) > 128 for prompt in prompts if isinstance(prompt, str))
    ):
        err(".codex-plugin/plugin.json: interface.defaultPrompt は3件以下・各128文字以下にする")
    for key in ("websiteURL", "privacyPolicyURL", "termsOfServiceURL"):
        value = interface.get(key)
        if value:
            parsed_url = urlparse(value)
            if parsed_url.scheme != "https" or not parsed_url.netloc:
                err(f".codex-plugin/plugin.json: interface.{key} は絶対 https URL にする")
    color = interface.get("brandColor")
    if color and not re.fullmatch(r"#[0-9A-Fa-f]{6}", color):
        err(".codex-plugin/plugin.json: interface.brandColor は #RRGGBB 形式にする")

# Codex 用マーケットプレイス: プラグイン名・source・policy の対応
codex_mp = parsed.get(".agents/plugins/marketplace.json", {})
mp_entries = codex_mp.get("plugins", [])
mp_names = [e.get("name") for e in mp_entries]
if codex.get("name") and codex["name"] not in mp_names:
    err(f".agents/plugins/marketplace.json: plugins に '{codex.get('name')}' のエントリが無い")
for entry in mp_entries:
    source = entry.get("source")
    if not isinstance(source, dict) or source.get("source") != "local" or not source.get("path"):
        err(f".agents/plugins/marketplace.json: '{entry.get('name')}' の source が不正")
    policy = entry.get("policy")
    if not isinstance(policy, dict):
        err(f".agents/plugins/marketplace.json: '{entry.get('name')}' の policy が無い")
        continue
    if policy.get("installation") not in {"NOT_AVAILABLE", "AVAILABLE", "INSTALLED_BY_DEFAULT"}:
        err(f".agents/plugins/marketplace.json: '{entry.get('name')}' の policy.installation が不正")
    if policy.get("authentication") not in {"ON_INSTALL", "ON_USE"}:
        err(f".agents/plugins/marketplace.json: '{entry.get('name')}' の policy.authentication が不正")
    if not entry.get("category"):
        err(f".agents/plugins/marketplace.json: '{entry.get('name')}' の category が無い")

# hooks.json が参照するスクリプトの実在
for event, entries in parsed.get("hooks/hooks.json", {}).get("hooks", {}).items():
    for entry in entries:
        for h in entry.get("hooks", []):
            m = re.search(r"\$\{CLAUDE_PLUGIN_ROOT\}/([^\"']+)", h.get("command", ""))
            if m and not (ROOT / m.group(1)).exists():
                err(f"hooks.json: {event} が参照する {m.group(1)} が存在しない")

# ---- 2. commands: frontmatter に description があること ----
commands = {}
for p in sorted((ROOT / "commands").glob("*.md")):
    fm, text = frontmatter(p)
    if fm is None:
        err(f"commands/{p.name}: frontmatter が無い")
        fm = {}
    if not fm.get("description"):
        err(f"commands/{p.name}: description が無い")
    commands[p.stem] = text

# ---- 3. agents: name がファイル名と一致し description / tools があること ----
agents = {}
for p in sorted((ROOT / "agents").glob("*.md")):
    fm, text = frontmatter(p)
    if fm is None:
        err(f"agents/{p.name}: frontmatter が無い")
        fm = {}
    if fm.get("name") != p.stem:
        err(f"agents/{p.name}: frontmatter の name（{fm.get('name')}）がファイル名と一致しない")
    for key in ("description", "tools"):
        if not fm.get(key):
            err(f"agents/{p.name}: {key} が無い")
    agents[p.stem] = text

# ---- 4. skills: name がディレクトリ名と一致し、無効な tools: を使っていないこと ----
skills = {}
for p in sorted((ROOT / "skills").glob("*/SKILL.md")):
    dirname = p.parent.name
    fm, text = frontmatter(p)
    if fm is None:
        err(f"skills/{dirname}: frontmatter が無い")
        fm = {}
    if fm.get("name") != dirname:
        err(f"skills/{dirname}: frontmatter の name（{fm.get('name')}）がディレクトリ名と一致しない")
    if not fm.get("description"):
        err(f"skills/{dirname}: description が無い")
    if "tools" in fm:
        err(f"skills/{dirname}: 'tools:' はスキルでは無効（'allowed-tools:' を使う）")
    skills[dirname] = text

# ---- 5. 相互参照（コマンド / ペルソナ / スキル）----
sources = {}
sources.update({f"commands/{k}.md": v for k, v in commands.items()})
sources.update({f"agents/{k}.md": v for k, v in agents.items()})
sources.update({f"skills/{k}/SKILL.md": v for k, v in skills.items()})

CMD_RE = re.compile(r"`/([0-9][a-z0-9-]*|status|next|auto-pilot)`")
PERSONA_RE = re.compile(r"担当ペルソナは `([a-z0-9-]+)`")
SKILL_RE = re.compile(r"`([a-z0-9-]+)` スキル")

for src, text in sources.items():
    for m in CMD_RE.finditer(text):
        if m.group(1) not in commands:
            err(f"{src}: 存在しないコマンド `/{m.group(1)}` を参照")
    for m in PERSONA_RE.finditer(text):
        if m.group(1) not in agents:
            err(f"{src}: 存在しないペルソナ `{m.group(1)}` を参照")
    for m in SKILL_RE.finditer(text):
        if m.group(1) not in skills:
            err(f"{src}: 存在しないスキル `{m.group(1)}` を参照")

# ---- 6. フェーズ総数の表記ゆれ ----
counts = {}
for name, text in commands.items():
    for m in re.finditer(r"全(\d+)フェーズ", text):
        counts.setdefault(m.group(1), []).append(f"commands/{name}.md")
if len(counts) > 1:
    err(f"フェーズ総数の表記ゆれ: {counts}")

# ---- 結果 ----
if errors:
    print(f"NG: {len(errors)} 件の問題を検出\n")
    for e in errors:
        print(f"  - {e}")
    sys.exit(1)
print(f"OK: commands={len(commands)} agents={len(agents)} skills={len(skills)} の整合性チェックにすべて合格")
