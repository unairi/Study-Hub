> **语言**: [English](README.md) | 中文

# Obsidian 官方 CLI Skill

Obsidian 官方 CLI 的完整参考（v1.12+）。文档覆盖全部 **95** 个核心命令。
适配最新的 Obsidian 1.13.7 (Installer 1.12.7)  版本

## 这是什么？

这个 OpenClaw skill 提供了 **Obsidian 官方 CLI 的完整访问**（v1.12+），让 AI agent 能够：

- 📝 **自动化笔记**：创建日记、会议记录、项目日志
- ✅ **管理任务**：切换任务状态、筛选、追踪进度
- 🔍 **搜索和整理**：查找笔记、创建链接、管理标签
- 🗄️ **操作数据库**：查询 base、创建条目、管理视图
- 🎨 **自定义工作区**：安装主题/插件、管理工作区、CSS snippets

**对于 OpenClaw 用户**：你的 AI 助手现在可以自动读取、编写和整理你的 Obsidian 库。

**对于开发者**：完整的 CLI 参考，包含 **95** 个命令，用于构建 Obsidian 自动化。

> ℹ️ 二进制文件叫 `obsidian-cli`，注册并被调用为 `obsidian`。Sync、Publish 等插件的命令只有在插件启用后才会出现在 `obsidian-cli help` 中。

## 前置条件

- Obsidian 1.12+（1.12.7+ 推荐）
- 平台：macOS、Windows 或 Linux
- Obsidian 必须运行中（CLI 通过 IPC 连接）
- 在 设置 → 通用 → 命令行界面 启用 CLI

## 安装步骤

### 第 1 步：在 Obsidian 中启用 CLI

设置 → 通用 → 命令行界面 → 打开开关。按照提示完成注册，**重启终端**让 PATH 生效。

### 第 2 步：验证 CLI 已注册

| 平台 | 验证命令 |
|------|----------|
| macOS | `ls -l /usr/local/bin/obsidian` |
| Windows | `Test-Path "$env:LOCALAPPDATA\Obsidian\Obsidian.com"` |
| Linux | `ls -l ~/.local/bin/obsidian` |

### 平台配置

#### macOS —— 软链 + 升级后重新软链的坑

CLI 注册后会在 `/usr/local/bin/obsidian` 创建软链接指向 `/Applications/Obsidian.app/Contents/MacOS/obsidian-cli`，需要管理员权限。

手动创建/修复：

```bash
sudo ln -sf /Applications/Obsidian.app/Contents/MacOS/obsidian-cli /usr/local/bin/obsidian
```

> ⚠️ **坑点：升级 Obsidian 后软链接会失效。** 二进制每次版本更新都会变。最快的修复就是上面的命令，或者到 设置 → 通用 把 CLI 关掉再打开让 Obsidian 重新注册。
>
> 顺手在 `~/.zshrc` 加个 alias：
> ```bash
> alias obsidian-refresh='sudo ln -sf /Applications/Obsidian.app/Contents/MacOS/obsidian-cli /usr/local/bin/obsidian'
> ```

不创建软链，直接调用：

```bash
export PATH="$PATH:/Applications/Obsidian.app/Contents/MacOS"
obsidian-cli version
```

#### Windows

注册会把 `Obsidian.com`（终端重定向器）放到安装目录并加入 PATH，需要**重启终端**才生效。

#### Linux

二进制复制到 `~/.local/bin/obsidian`，确保该目录在 PATH 中：

```bash
export PATH="$PATH:$HOME/.local/bin"
```

如果缺失：

```bash
cp /path/to/Obsidian/obsidian-cli ~/.local/bin/obsidian
chmod 755 ~/.local/bin/obsidian
```

### 测试

```bash
obsidian version
obsidian vault
```

## OpenClaw 使用场景

### 📅 日记自动化

```bash
obsidian daily
obsidian daily:append content="## 今日任务\n- [ ] 审查代码\n- [ ] 写文档"
```

### 📝 会议记录

```bash
obsidian create name="会议 2026-03-01" content="# 团队同步\n\n..."
obsidian property:set name="类型" value="会议" file="会议 2026-03-01"
obsidian bookmark file="会议 2026-03-01.md"
```

### ✅ 任务管理

```bash
obsidian tasks daily todo
obsidian task daily line=3 toggle
obsidian search query="- [ ]" path="Projects"
```

### 🔍 知识搜索与组织

```bash
obsidian search query="项目" path="工作"
obsidian backlinks file="项目概览"
obsidian orphans
```

### 📊 数据库操作

```bash
obsidian bases
obsidian base:query file="Projects" format=json
obsidian base:create name="新项目" content="描述..."
```

### 🎨 工作区定制

```bash
obsidian plugin:install id="dataview" enable
obsidian theme:set name="Minimal"
obsidian snippet:enable name="my-snippet"
```

## 快速示例

```bash
# 日记
obsidian daily
obsidian daily:append content="- [ ] 任务"

# 文件
obsidian create name="笔记" content="你好"
obsidian read file="菜谱"
obsidian search query="会议"

# 任务
obsidian tasks daily todo
obsidian task daily line=3 toggle

# 标签与属性
obsidian tags counts sort=count
obsidian property:set name="status" value="done" file="笔记"

# 书签
obsidian bookmark file="重要.md"
obsidian bookmarks

# 数据库
obsidian bases
obsidian base:query file="MyBase" format=json

# 历史
obsidian history file="笔记"
obsidian history:restore file="笔记" version=3

# 插件
obsidian plugins filter=community
obsidian plugin:install id="dataview" enable

# 开发者
obsidian devtools
obsidian eval code="app.vault.getFiles().length"
```

> **Sync**、**Publish** 插件的命令只在插件启用后才出现，重新跑 `obsidian-cli help` 即可看到。

## 集成建议

### 最佳实践

1. **保持 Obsidian 运行**：CLI 需要 Obsidian 应用打开
2. **优先使用 `file=`**：按 basename 解析，跨文件夹更灵活
3. **批量操作**：组合命令完成复杂工作流
4. **错误处理**：在调用 CLI 前检查 Obsidian 是否在运行
5. **升级后重新软链**：macOS 上二进制每次版本更新都变，把 `obsidian-refresh` alias 备在手边

### 常见模式

**晨间例行：**
```bash
obsidian daily
obsidian daily:append content="## 今日目标\n- [ ] 审 PR\n- [ ] 写文档"
obsidian tasks daily todo
```

**带元数据的笔记创建：**
```bash
obsidian create name="文章灵感" content="# 新文章\n\n灵感：..."
obsidian property:set name="status" value="draft" file="文章灵感"
obsidian property:set name="tags" value="写作" file="文章灵感"
obsidian bookmark file="文章灵感.md"
```

**搜索与链接：**
```bash
obsidian search query="机器学习" path="研究"
obsidian backlinks file="ML 概览"
obsidian links file="ML 概览"
```

**工作区配置：**
```bash
obsidian plugin:enable id="dataview"
obsidian theme:set name="Minimal"
obsidian snippet:enable name="wide-view"
```

### 错误处理

```bash
# 检查 Obsidian 是否在运行
if pgrep -x "Obsidian" > /dev/null; then
    obsidian daily
else
    echo "请先启动 Obsidian"
fi
```

## 完整文档

详细命令参考见 [SKILL.md](SKILL.md)（包含 95 个命令的完整参数说明和软链修复方法）。

## 常见问题排查

### "无法连接 Obsidian"
- 确认 Obsidian 在运行
- 设置 → 通用 → 命令行界面 已启用

### "command not found: obsidian"
```bash
# macOS：（重新）创建软链
sudo ln -sf /Applications/Obsidian.app/Contents/MacOS/obsidian-cli /usr/local/bin/obsidian

# Linux：如果 ~/.local/bin/obsidian 不存在
cp /path/to/Obsidian/obsidian-cli ~/.local/bin/obsidian
chmod 755 ~/.local/bin/obsidian

# 或者直接用全路径
/Applications/Obsidian.app/Contents/MacOS/obsidian-cli version
```

### 升级 Obsidian 后命令突然失效
- 二进制每次版本更新都变 —— 重新创建软链（见上），或者到 设置 → 通用 把 CLI 关掉再打开重新注册

### "file not found"
- `file=名称`：wikilink 风格，按 basename 解析（不带 .md）
- `path=文件夹/笔记.md`：精确路径

### 多 vault
```bash
# 指定 vault（必须是第一个参数）
obsidian vault="工作" daily
obsidian vault="笔记" search query="测试"
```

### 插件相关命令没出现
- 部分命令只在对应插件启用后才出现（Sync → `sync:*`，Publish → `publish:*`）
- 到 设置 → 第三方插件 启用 Sync / Publish，然后重跑 `obsidian-cli help` 即可看到

## 资源

- **官方文档**：https://obsidian.md/help/cli
- **Obsidian 下载**：https://obsidian.md/download
- **GitHub 镜像**：https://github.com/alexanderkinging/obsidian-official-cli
- **ClawHub**：https://clawhub.ai/obsidian-cli-official