# IWasKing MouseClick 9.0.0

首个完整开源版本，面向 Windows x64。

## Highlights

- 从可维护源码重新构建，不再依赖旧程序字节码补丁
- 全局快捷键到屏幕坐标的点击映射
- 多配置方案、默认方案和窗口标题自动切换
- 全新的 IWasKing 极简 King 视觉与品牌图标
- 完全移除机器码、激活码及授权校验
- 兼容已有 `configuration/*.json` 与 `default.ini`

## Upgrade

退出旧程序，备份原目录，然后用 `IWasKing_MouseClick.exe` 替换旧的程序文件。保留原有 `configuration` 和 `default.ini` 即可沿用配置。

## Verification

- 10 项自动测试通过
- UI 启动测试通过
- 添加映射、录入组合键、获取坐标、保存和全局触发均已实机验证
- SHA-256 校验值随发布包提供

## Notes

发布 EXE 未进行商业代码签名，Windows 可能显示“未知发布者”。源代码、可复现构建脚本和 CI 配置均包含在仓库中，可自行审计和构建。
