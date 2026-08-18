# Contributing

感谢为 IWasKing MouseClick 提交改进。

## 开发流程

1. Fork 项目并从主分支创建短生命周期分支。
2. 在 Windows 与 Python 3.11+ 环境安装开发依赖：`python -m pip install -e ".[dev]"`。
3. 修改代码并为行为变化补充测试。
4. 运行 `python -m pytest -q`。
5. 提交 Pull Request，说明动机、用户可见变化和验证方法。

## 代码要求

- 保持配置文件向后兼容，除非变更记录明确说明迁移方式。
- 不引入联网追踪、遥测、机器码或激活逻辑。
- UI 保持皇家靛蓝、象牙白与克制黄铜金的简约方向。
- 产品与作者署名只使用 `IWasKing`。
- 不要提交生成目录、虚拟环境、用户配置或个人数据。

## 提交问题

普通缺陷可提交公开 Issue，并附上 Windows 版本、复现步骤和预期结果。安全问题不要公开披露，按 `SECURITY.md` 处理。
