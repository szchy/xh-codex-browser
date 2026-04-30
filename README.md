# XH-CODEX Browser

XH-CODEX Browser 是一个基于 Python、PySide6 和 Qt WebEngine 的轻量桌面浏览器。

## 定位

- 中文优先的桌面浏览体验
- 基于 Qt WebEngine 的 Chromium 系能力
- 本地优先的收藏、历史、密码和便签功能
- 可直接打包为 Windows 浏览器 `.exe` 与安装器 `.exe`

## 主要功能

- 多标签页浏览与地址栏联想
- 历史记录搜索与最近关闭标签恢复
- 收藏夹分组与书签栏
- 本地密码库，支持导入和导出
- 下载管理，支持重试、打开文件、打开目录
- 主题切换、页面缩放、阅读模式
- 隐私标签页与独立无痕配置
- 启动主密码与快速锁定
- 命令面板、标签搜索、页内查找
- 离线五子棋
- 本地便签页 `xh://notes`
- 轻量广告与跟踪拦截
- 专注模式与页面截图

## 内置页面

- `xh://go`
- `xh://settings`
- `xh://gomoku`
- `xh://notes`

## 安装包体积

- 当前安装器大小约为 `249 MB`
- 基于你提供的 `2026 年主流 Chromium 浏览器安装包横向对比数据`，XH-CODEX Browser 的安装包大小约处于 `第 6 到第 7 小` 区间
- 这是一条基于横向对比数据的介绍性文案，不是统一官方榜单

## License

本项目采用 `MIT License`。

这意味着：

- 允许商用
- 允许修改
- 允许分发
- 允许私有闭源再利用

完整文本见 `LICENSE`。

## 构建

先安装依赖：

```powershell
pip install -r requirements.txt
```

构建浏览器：

```powershell
build_exe.bat
```

构建安装器：

```powershell
build_installer.bat
```

## 构建产物

- 浏览器目录：`dist/XH-CODEX-Browser`
- 浏览器主程序：`dist/XH-CODEX-Browser/XH-CODEX-Browser.exe`
- 安装器：`dist/XH-CODEX-Installer.exe`

## 发布建议

- 用 Releases 上传安装器，而不是只上传源码
- Release 说明里同时给出系统要求
- 当前版本推荐运行于 `Windows 10/11 64 位`

相关文档：

- `docs/OPEN_SOURCE_RELEASE.md`
- `docs/RELEASE_PUBLISHING.md`
- `docs/LICENSE_OPTIONS.md`

## 说明

- 这个项目不是自研浏览器内核，底层 Web 能力来自 Qt WebEngine
- 当前密码保护主要针对 Windows，优先使用 DPAPI
- 内置拦截器是轻量规则，不是完整广告拦截器
