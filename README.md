# ixunfei-docx-writer

**简体中文** | [English](README.en.md)

> **维护状态：已被 `ixf-toolbox` 取代。** 新安装和后续功能请使用
> [`ixf-toolbox`](https://github.com/serialq7ic4/ixf-toolbox)。迁移命令映射见
> [`docs/migration-from-legacy.md`](https://github.com/serialq7ic4/ixf-toolbox/blob/main/docs/migration-from-legacy.md)。
> 本仓库保留最后的 `ixfwrite` 实现用于历史兼容，不再规划新功能。

让 Codex、Claude Code 等本地 coding agent 将 Markdown 发布为已授权的 i讯飞/LarkShell docx 文档，或将确认后的 Objective / Key Result 内容写入 OKR 页面。

> 面向 Codex / Claude Code 使用，`ixfwrite` 作为本地执行引擎；复用本机登录态，无服务端，无遥测，不需要飞书开放平台应用。

<p>
  <img alt="python" src="https://img.shields.io/badge/Python-3.11%2B-3776AB">
  <img alt="platform" src="https://img.shields.io/badge/platform-macOS%20%7C%20Windows%20experimental-lightgrey">
  <img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-green">
</p>

`ixunfei-docx-writer` 默认作为 Codex / Claude Code skill 安装和使用。Python 包是实现事实来源，skill 只负责调用 `ixfwrite`。

- 将本地 Markdown 发布为新的 docx 文档。
- 创建或修改指定 OKR Objective 及其 Key Results。
- 默认 dry-run，实际写入必须显式传入 `--apply`。
- 复用本机 i讯飞/LarkShell 桌面端登录态。
- 提供 Codex / Claude Code skill 安装和显式更新命令。
- Cookie 和诊断信息留在本机，不做遥测。

本项目不是浏览器扩展、常驻服务、同步工具或批量数据迁移产品。

## 安装到 Codex / Claude Code

推荐让当前使用的 agent 直接安装 GitHub Release wheel，再注册对应 skill。

### Codex

```bash
python -m pip install "ixunfei-docx-writer[crypto] @ https://github.com/serialq7ic4/ixunfei-docx-writer/releases/download/v0.1.0/ixunfei_docx_writer-0.1.0-py3-none-any.whl"
ixfwrite setup skills --runtimes codex --json
ixfwrite --version
```

### Claude Code

```bash
python -m pip install "ixunfei-docx-writer[crypto] @ https://github.com/serialq7ic4/ixunfei-docx-writer/releases/download/v0.1.0/ixunfei_docx_writer-0.1.0-py3-none-any.whl"
ixfwrite setup skills --runtimes claude-code --json
ixfwrite --version
```

### 同时安装

```bash
python -m pip install "ixunfei-docx-writer[crypto] @ https://github.com/serialq7ic4/ixunfei-docx-writer/releases/download/v0.1.0/ixunfei_docx_writer-0.1.0-py3-none-any.whl"
ixfwrite setup skills --runtimes auto --json
```

Windows 安装时将 `[crypto]` 替换为 `[windows]`。Windows cookie 导出已有 CI 和单元测试覆盖，但真实桌面环境仍属于实验支持。

## 在 Agent 里使用

安装 skill 后，可以直接让 agent 发布本地 Markdown：

> 请用 ixunfei-docx-writer 将 `notes/review.md` 发布到 `https://tenant.example.test`，先 dry-run，确认后再实际写入。

也可以让 agent 写入经过确认的 OKR：

> 请用 ixunfei-docx-writer 将我确认后的 O3 和 3 个 KR 写入这个 OKR 页面，只修改 O3，先展示 dry-run 计划。

所有远程写入都应先检查 dry-run 输出，再由用户明确确认后使用 `--apply`。

## 手动使用

### 1. 导出本地会话

```bash
ixfwrite cookies export \
  --provider auto \
  --output /tmp/ixunfei_writer_cookies.json

ixfwrite doctor \
  --json \
  --cookies /tmp/ixunfei_writer_cookies.json
```

Cookie 文件是敏感凭据，不要提交、截图或粘贴到 issue。

### 2. 发布 Markdown

默认只做 dry-run：

```bash
ixfwrite docx publish notes/review.md \
  --base-url https://tenant.example.test
```

确认标题和 block 统计后实际发布：

```bash
ixfwrite docx publish notes/review.md \
  --base-url https://tenant.example.test \
  --cookies /tmp/ixunfei_writer_cookies.json \
  --apply
```

### 3. 写入 OKR

输入文件示例：

```json
[
  {
    "objective": "提升核心服务稳定性与交付效率",
    "krs": [
      "完成关键链路风险治理并形成复盘机制",
      "降低高频故障的恢复时间",
      "完善容量与变更检查流程"
    ]
  }
]
```

只修改 O3，默认 dry-run：

```bash
ixfwrite okr write \
  --url "https://tenant.example.test/okr/user/example/?okrId=example" \
  --input okr.json \
  --cookies /tmp/ixunfei_writer_cookies.json \
  --objective-index 3
```

确认计划后实际写入：

```bash
ixfwrite okr write \
  --url "https://tenant.example.test/okr/user/example/?okrId=example" \
  --input okr.json \
  --cookies /tmp/ixunfei_writer_cookies.json \
  --objective-index 3 \
  --apply
```

`--objective-index` 用于只修改指定 Objective，并验证其他 Objective 未被改变。`--prune` 会删除输入中没有保留的内容，仅在明确需要时使用。

## 命令

| 命令 | 用途 |
|---|---|
| `ixfwrite docx publish` | 将 Markdown 发布为 docx 文档 |
| `ixfwrite okr write` | 创建或修改 Objective / KR |
| `ixfwrite cookies export` | 导出本机桌面端登录态 |
| `ixfwrite doctor` | 检查 cookie 元数据，不打印 cookie 值 |
| `ixfwrite setup skills` | 安装 Codex / Claude Code skill |
| `ixfwrite update check` | 检查最新 GitHub Release 并输出升级命令 |
| `ixfwrite update skills` | 从当前已安装包刷新 skill |
| `ixfwrite --version` | 输出版本 |

## 更新

项目不做静默更新：

```bash
ixfwrite update check
```

执行输出的升级命令后，刷新本地 skill：

```bash
ixfwrite update skills --runtimes auto --json
```

`update skills` 只更新 skill wrapper，不会自动升级 Python 包。

## 支持平台

| 平台 | 状态 | 说明 |
|---|---|---|
| macOS | Tier 1 | 从本机 LarkShell profile 读取并通过 Keychain 解密 cookie。 |
| Windows | CI-tested / experimental | 通过 DPAPI 和 `pywin32` 解密 cookie，仍需更多真实桌面环境验证。 |

Linux 不支持桌面会话导出。详见 [`docs/supported-platforms.md`](docs/supported-platforms.md)。

## 隐私与安全

- 实际写入仅发送到用户提供并已授权访问的租户地址。
- POSIX 系统上的 Cookie 导出文件权限设为 `0600`；Windows 依赖用户目录 ACL，命令不打印 cookie 值。
- 远程写入默认 dry-run，必须显式使用 `--apply`。
- 不要提交 cookie、完整私有 URL、内部响应、私人文档或 OKR 内容。
- 使用前确认你对目标文档或 OKR 页面拥有写入权限。

参见 [`PRIVACY.md`](PRIVACY.md) 和 [`SECURITY.md`](SECURITY.md)。

## 开发

```bash
git clone https://github.com/serialq7ic4/ixunfei-docx-writer.git
cd ixunfei-docx-writer
python -m pip install -e ".[crypto,dev]"
python -m compileall -q src
python -m pytest -q
python -m ruff check .
python -m build
scripts/smoke.sh
```

版本记录见 [`CHANGELOG.md`](CHANGELOG.md)，发布流程见 [`docs/release.md`](docs/release.md)，贡献规范见 [`CONTRIBUTING.md`](CONTRIBUTING.md)。
