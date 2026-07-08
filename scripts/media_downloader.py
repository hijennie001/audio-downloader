#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
音频下载工具

用法:
    python media_downloader.py <链接>
    python media_downloader.py <链接1> <链接2> ...
    python media_downloader.py            # 不带参数时进入交互模式，逐条粘贴链接

支持: 小宇宙、B站、抖音、今日头条(头条视频/西瓜)、YouTube 等 yt-dlp 覆盖的站点。
所有链接（含视频链接）都只下载/提取【音频】，统一保存到 D:\\04 音视频
"""

import os
import re
import sys
import json
import html


def _default_download_dir() -> str:
    """决定音频保存目录，保证在任意电脑上都能用：
    1. 环境变量 AUDIO_DOWNLOAD_DIR 优先（用户可自定义）；
    2. 否则若存在 D 盘，用 D:\\04 音视频（原电脑习惯）；
    3. 否则退回到 用户主目录\\Downloads\\04 音视频（任何系统都可写）。
    目录不存在会自动创建，因此“文件夹缺失”本身不会导致失败。
    """
    env = os.environ.get("AUDIO_DOWNLOAD_DIR")
    if env:
        return env
    if os.name == "nt" and os.path.exists("D:\\"):
        return r"D:\04 音视频"
    return os.path.join(os.path.expanduser("~"), "Downloads", "04 音视频")


# 统一下载目录（可用环境变量 AUDIO_DOWNLOAD_DIR 覆盖）
DOWNLOAD_DIR = _default_download_dir()


def ensure_dir():
    os.makedirs(DOWNLOAD_DIR, exist_ok=True)


def sanitize(name: str) -> str:
    """清理文件名中 Windows 不允许的字符。"""
    name = html.unescape(name or "").strip()
    name = re.sub(r'[\\/:*?"<>|\r\n\t]', " ", name)
    name = re.sub(r"\s+", " ", name).strip()
    return name[:120] or "media"


def is_xiaoyuzhou(url: str) -> bool:
    return "xiaoyuzhoufm.com" in url


def download_xiaoyuzhou(url: str):
    """小宇宙不在 yt-dlp 支持列表，直接解析页面拿音频直链。"""
    import requests

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
        )
    }
    print(f"[小宇宙] 解析页面: {url}")
    resp = requests.get(url, headers=headers, timeout=30)
    resp.raise_for_status()
    text = resp.text

    # 标题
    m_title = re.search(r'<meta[^>]+property="og:title"[^>]+content="([^"]+)"', text)
    title = sanitize(m_title.group(1)) if m_title else "xiaoyuzhou_episode"

    # 音频直链：优先 og:audio，其次页面内嵌 JSON 里的 m4a/mp3
    audio_url = None
    m_audio = re.search(r'<meta[^>]+property="og:audio"[^>]+content="([^"]+)"', text)
    if m_audio:
        audio_url = html.unescape(m_audio.group(1))
    if not audio_url:
        m_json = re.search(r'"(https?://[^"]+?\.(?:m4a|mp3))"', text)
        if m_json:
            audio_url = m_json.group(1)

    if not audio_url:
        print("[小宇宙] 未能解析出音频地址，页面结构可能已变化。")
        return False

    ext = ".m4a" if ".m4a" in audio_url.split("?")[0] else ".mp3"
    dest = os.path.join(DOWNLOAD_DIR, title + ext)
    print(f"[小宇宙] 开始下载音频 -> {dest}", flush=True)

    import time
    with requests.get(audio_url, headers=headers, stream=True, timeout=60) as r:
        r.raise_for_status()
        total = int(r.headers.get("content-length", 0))
        done = 0
        last = 0.0
        with open(dest, "wb") as f:
            for chunk in r.iter_content(chunk_size=1 << 16):
                if chunk:
                    f.write(chunk)
                    done += len(chunk)
                    now = time.time()
                    if now - last >= 0.5:   # 每 0.5 秒刷新一次，避免刷屏
                        last = now
                        mb = done / 1024 / 1024
                        if total:
                            pct = done * 100 // total
                            print(f"\r  进度 {pct:3d}%  ({mb:.1f} MB)      ",
                                  end="", flush=True)
                        else:
                            print(f"\r  已下载 {mb:.1f} MB      ",
                                  end="", flush=True)
        print(flush=True)
    print(f"[小宇宙] 完成: {dest}", flush=True)
    return True


def download_with_ytdlp(url: str):
    """B站/抖音/头条/YouTube 等交给 yt-dlp，只提取音频并转成 mp3。"""
    from yt_dlp import YoutubeDL

    ydl_opts = {
        "outtmpl": os.path.join(DOWNLOAD_DIR, "%(title).120B [%(id)s].%(ext)s"),
        "format": "bestaudio/best",      # 只取最佳音频流
        "restrictfilenames": False,
        "windowsfilenames": True,
        "noplaylist": False,             # 播放列表/合集则整体下载
        "ignoreerrors": True,
        "retries": 5,
        "concurrent_fragment_downloads": 4,
        "postprocessors": [
            # 抽取音频并统一转码成 mp3
            {"key": "FFmpegExtractAudio", "preferredcodec": "mp3",
             "preferredquality": "192"},
            {"key": "FFmpegMetadata"},
        ],
    }
    print(f"[音频] 下载并转码为 mp3: {url}", flush=True)
    with YoutubeDL(ydl_opts) as ydl:
        code = ydl.download([url])
    ok = code == 0
    print(f"[音频] {'完成' if ok else '出错'}: {url}", flush=True)
    return ok


def process(url: str):
    url = url.strip()
    if not url:
        return False
    try:
        if is_xiaoyuzhou(url):
            return download_xiaoyuzhou(url)
        return download_with_ytdlp(url)
    except Exception as e:
        print(f"[错误] {url}\n       {e}")
        return False


def main():
    # 让打印实时显示，避免在 bat 窗口里“卡着不动”的错觉
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    ensure_dir()
    urls = [a for a in sys.argv[1:] if a.strip()]

    if not urls:
        print("=" * 50, flush=True)
        print("  粘贴一个链接后按回车；可继续粘贴更多。", flush=True)
        print("  全部贴完后，再按一次回车（空行）即开始下载。", flush=True)
        print("=" * 50, flush=True)
        try:
            while True:
                line = input("链接> ").strip()
                if not line:
                    if urls:
                        break            # 已有链接，空行 = 开始下载
                    print("  还没有链接，请先粘贴一个。", flush=True)
                    continue
                urls.append(line)
                print(f"  ✔ 已添加第 {len(urls)} 个。再贴一个，或直接回车开始下载。", flush=True)
        except (EOFError, KeyboardInterrupt):
            pass

    if not urls:
        print("没有输入链接。", flush=True)
        return

    print(f"\n共 {len(urls)} 个链接，保存目录: {DOWNLOAD_DIR}\n" + "-" * 50, flush=True)
    ok = 0
    for i, u in enumerate(urls, 1):
        print(f"\n[{i}/{len(urls)}]", flush=True)
        if process(u):
            ok += 1
    print("-" * 50, flush=True)
    print(f"完成 {ok}/{len(urls)}。文件在: {DOWNLOAD_DIR}", flush=True)


if __name__ == "__main__":
    main()
