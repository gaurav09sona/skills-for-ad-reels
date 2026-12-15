# Web Design 工作台

这个项目用于在 Codex 中调用 `web-design-engineer` skill，优化指定文件夹里的 Web 项目。

当前 skill 已放在：

```text
.agents/skills/web-design-engineer/
```

Codex 打开本项目时，会从这个目录发现该 skill。

## 怎么打开这个项目

在 Codex 中把工作目录打开到本项目根目录：

```text
G:\testandtest\Web-Design
```

如果 skill 没有出现，重启 Codex 或新开一个线程后再试。

## 怎么指定目标项目

请在提示词里写清楚目标项目的绝对路径，以及要优化的页面或模块。

示例：

```text
使用 $web-design-engineer 优化 G:\projects\demo-app 的首页。
先理解现有设计和代码结构，只给方案，不要修改。
```

```text
使用 $web-design-engineer 优化 G:\projects\demo-app 的 dashboard 页面。
确认设计系统后再修改代码。
```

目标项目路径必须是你希望被修改的项目路径。默认不会修改本工作台目录。

## 常用提示词模板

只分析，不修改：

```text
使用 $web-design-engineer 分析 G:\projects\demo-app 的首页视觉问题。
只给设计判断和改造方案，不要修改文件。
```

先确认设计方向，再修改：

```text
使用 $web-design-engineer 优化 G:\projects\demo-app 的首页。
先读取真实代码和样式，给出设计系统，等我确认后再修改。
```

优化指定页面：

```text
使用 $web-design-engineer 优化 G:\projects\demo-app 的 dashboard 页面。
保留现有技术栈，不新增依赖。修改后运行项目已有检查命令。
```

做视觉评审：

```text
使用 $web-design-engineer review G:\projects\demo-app 的当前 Web UI。
指出主要视觉问题、最小修改方案和需要验证的地方。
```

## 固定规则

- 先读取目标项目真实文件、依赖和页面结构。
- 如果目标项目有 `AGENTS.md`，必须先读。
- 先给设计判断和设计系统，不直接大改。
- 保留 skill 的确认点：设计系统确认后做 v0，v0 确认后再完整构建。
- 不擅自引入新框架或新依赖。
- 修改后必须运行目标项目已有检查命令，或做浏览器验证。
