# audio-downloader

一个 Claude Code / Ducc skill，也可作为独立命令行工具使用：给一个链接就把它下载成音频文件。

- 支持 **小宇宙、B站、抖音、今日头条/西瓜、YouTube** 等站点
- 视频链接会**自动只提取音频并转成 mp3**，不保存画面
- 支持单个/多个链接和交互式粘贴

## 作为 Skill 安装

把 `audio-downloader` 目录放到你的 skills 目录下（例如 `~/.claude/skills/audio-downloader`），Claude 会根据 `SKILL.md` 自动调用。

## 作为命令行工具

```
python -m pip install -r requirements.txt   # 需要 ffmpeg 在 PATH 中
python scripts/media_downloader.py "<链接>"
```

## 保存位置

默认保存到（不存在会自动创建）：

- `AUDIO_DOWNLOAD_DIR` 环境变量指定的目录（若设置）
- Windows 有 D 盘：`D:\04 音视频`
- 其它：`~/Downloads/04 音视频`

详见 [SKILL.md](SKILL.md)。

## 依赖

- Python 3.8+
- Python 包：`yt-dlp`、`requests`
- `ffmpeg`（视频转音频需要）
