# Security Policy

## Supported versions

当前只维护最新的 `9.x` 版本。

## Reporting a vulnerability

请使用 [GitHub 私密漏洞报告](https://github.com/0ra1/IWasKing-MouseClick/security/advisories/new) 联系维护者，不要在公开 Issue 中披露可利用细节、个人数据或敏感日志。

报告建议包含：受影响版本、复现条件、潜在影响和可行的缓解方式。维护者确认问题后会尽快给出处理状态，并在修复发布后公开必要说明。

## Local security model

应用使用全局键盘钩子和 Windows 输入 API 完成本地自动点击；不主动联网，也不上传快捷键、坐标、窗口标题或日志。配置和日志仅保存在或显示于本机。
