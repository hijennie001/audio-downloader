---
name: audio-downloader
description: 从链接下载音频。支持小宇宙、B站、抖音、今日头条、YouTube 等站点；视频链接会自动只提取音频并转成 mp3。当用户给出一个音频/播客/视频链接并希望下载为音频文件时使用。
---

# 音频下载 (audio-downloader)

给一个链接，下载成音频文件，统一保存到一个目录。视频类链接（B站/抖音等）会自动**只提取音频并转码为 mp3**，不下载画面。

## 支持的站点

- **小宇宙** (xiaoyuzhoufm.com)：直接解析页面抓取原始音频 (m4a/mp3)
- **B站、抖音、今日头条/西瓜视频、YouTube** 等 yt-dlp 覆盖的站点：提取最佳音频流 → 转 mp3 (192kbps)

## 依赖

- Python 3.8+
- `yt-dlp`、`requests`（Python 包）
- `ffmpeg`（用于把视频音轨转码成 mp3，需在 PATH 中）

安装 Python 依赖：

```
python -m pip install -U yt-dlp requests
```

ffmpeg 安装：Windows 可用 `winget install Gyan.FFmpeg`，mac 用 `brew install ffmpeg`，Linux 用系统包管理器。

## 使用方法

单个或多个链接：

```
python scripts/media_downloader.py "<链接1>" "<链接2>"
```

交互模式（不带参数，逐条粘贴链接，空行回车开始下载）：

```
python scripts/media_downloader.py
```

## 保存目录

按以下优先级决定，**目录不存在会自动创建**：

1. 环境变量 `AUDIO_DOWNLOAD_DIR`（若设置，优先使用）
2. Windows 且存在 D 盘：`D:\04 音视频`
3. 其它情况：`<用户主目录>/Downloads/04 音视频`

自定义保存位置（示例）：

```
# Windows (PowerShell)
$env:AUDIO_DOWNLOAD_DIR="D:\我的音频"; python scripts/media_downloader.py "<链接>"

# macOS / Linux
AUDIO_DOWNLOAD_DIR="$HOME/Music/podcasts" python scripts/media_downloader.py "<链接>"
```

## 说明

- 需要登录才能访问的内容（会员/私密视频）可能失败，需要额外导入浏览器 cookie。
- 播放列表/合集链接会整体下载。
