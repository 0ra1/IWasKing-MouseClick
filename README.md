# IWasKing MouseClick

[![CI](https://github.com/0ra1/IWasKing-MouseClick/actions/workflows/ci.yml/badge.svg)](https://github.com/0ra1/IWasKing-MouseClick/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/0ra1/IWasKing-MouseClick)](https://github.com/0ra1/IWasKing-MouseClick/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-B8944A.svg)](LICENSE)

![IWasKing icon](assets/iwasking.png)

面向 Windows 的开源快捷键坐标控制台。把一组全局快捷键映射到屏幕坐标，触发时执行一次左键点击，并把鼠标恢复到触发前的位置。

> 唯一品牌与作者署名：**IWasKing**

## 功能

- 全局快捷键映射：新增、修改、删除、清空和恢复默认
- 多配置方案：切换、新建、删除与设置默认方案
- 自动模式：当前台窗口标题与配置名称一致时自动切换
- 实用工具：读取当前鼠标坐标、点击状态提示与运行日志
- 本地运行：不联网，不收集数据，不包含机器码、激活码或授权服务器
- 单文件发布：可构建为一个 Windows EXE

## 下载与使用

从 [Releases](https://github.com/0ra1/IWasKing-MouseClick/releases) 下载 `IWasKing_MouseClick.exe` 后直接运行。程序会在 EXE 旁创建：

- `configuration/*.json`：各配置方案的快捷键数据
- `default.ini`：当前默认方案与手动/自动模式

如果从旧版本迁移，把新 EXE 放在原有 `configuration` 和 `default.ini` 旁即可继续使用已有配置。

### 基本操作

1. 点击“添加映射”，填写功能名称。
2. 点击“录入组合键”，按下并松开完整组合键。
3. 把鼠标移到目标位置，点击“获取当前坐标”。
4. 保存映射；之后在任意普通权限窗口中按该组合键即可触发。

快捷操作：`Ctrl+N` 新建映射、`Delete` 删除选中映射、`F1` 打开关于页。

> 如果目标软件以管理员身份运行，Windows 会阻止普通权限程序向它发送输入。此时需要让本程序使用相同权限运行。

## 从源码运行

要求：Windows 10/11、Python 3.11 或更高版本。

```powershell
python -m pip install -e .
python -m iwasking_mouseclick
```

## 测试与构建

安装开发依赖并运行测试：

```powershell
python -m pip install -e ".[dev]"
python -m pytest -q
```

执行可复现构建脚本：

```powershell
.\build.ps1
```

成品输出到 `release/IWasKing_MouseClick.exe`。构建脚本会先生成品牌图标、运行测试，再调用 PyInstaller 打包。

## 配置格式

每个 JSON 文件是一组映射：

```json
[
  {
    "keys": ["ctrl", "f8"],
    "x": 960,
    "y": 540,
    "name": "示例功能"
  }
]
```

组合键按键名来自 `keyboard` 库，并在保存前统一转成小写和稳定顺序。

## 项目结构

```text
src/iwasking_mouseclick/  应用源码
tests/                    核心逻辑测试
tools/                    图标等构建工具
assets/                   README 与 EXE 品牌资源
build.ps1                 Windows 构建入口
```

## 参与开发与安全

提交代码前请阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。安全问题请按 [SECURITY.md](SECURITY.md) 的方式报告。版本变化记录在 [CHANGELOG.md](CHANGELOG.md)。

## 许可证

Copyright © 2026 IWasKing。使用 [MIT License](LICENSE) 开源。
