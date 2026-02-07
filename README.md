# 🎵 MusicConverter - 音乐格式转换器

将 QQ音乐、网易云音乐的加密格式转换为通用音频格式（MP3/FLAC）。

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey.svg)

## ✨ 功能特性

- 🎨 **现代化界面** - CustomTkinter 深色主题
- 📁 **拖拽上传** - 直接拖拽文件到窗口
- ⚡ **批量处理** - 多线程并发转换
- 📜 **历史记录** - 自动保存转换记录
- 🏷️ **标题格式** - 支持多种文件名模板
- 📦 **一键打包** - PyInstaller 生成独立 EXE

## 📋 支持的格式

| 来源 | 格式 |
|------|------|
| QQ音乐 | `.qmc0`, `.qmc3`, `.qmcflac`, `.mflac`, `.mgg` |
| 网易云 | `.ncm` |

## 🚀 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 启动程序

```bash
python main.py
```

### 命令行使用

```bash
# 转换单个文件
python main.py path/to/song.qmcflac

# 批量转换目录
python main.py path/to/music/folder
```

## 📦 打包为 EXE

```bash
pip install pyinstaller
pyinstaller build.spec
```

生成的可执行文件位于 `dist/MusicConverter.exe`

## 🛠️ 项目结构

```
music_converter/
├── main.py              # 程序入口
├── core/
│   ├── qmc_decoder.py   # QQ音乐解密
│   ├── ncm_decoder.py   # 网易云解密
│   └── converter.py     # 转换管理器
├── gui/
│   ├── app.py           # 主窗口
│   ├── components.py    # UI 组件
│   └── themes.py        # 主题配置
└── utils/
    ├── history.py       # 历史记录
    └── title_formatter.py # 标题格式化
```

## ⚠️ 免责声明

本工具仅供个人学习研究使用，请确保您拥有所转换音乐的合法使用权。

## 📄 License

[MIT License](LICENSE)
