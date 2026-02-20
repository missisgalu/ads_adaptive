#!/usr/bin/env python3
"""
Универсальный скрипт: конвертация видео в 16:9 с размытым фоном (без чёрных полос).
Папка input -> обработка -> папка output.
"""

import os
import subprocess
import sys
from pathlib import Path

# Папки относительно скрипта (можно задать абсолютные пути)
SCRIPT_DIR = Path(__file__).resolve().parent
INPUT_DIR = SCRIPT_DIR / "input"
OUTPUT_DIR = SCRIPT_DIR / "output"

VIDEO_EXT = {".mp4", ".mov", ".mkv", ".avi", ".webm", ".m4v", ".flv"}


def find_videos(folder: Path):
    """Все видеофайлы в папке (без рекурсии)."""
    if not folder.is_dir():
        return []
    return [f for f in folder.iterdir() if f.is_file() and f.suffix.lower() in VIDEO_EXT]


def run_ffmpeg(input_path: Path, output_path: Path) -> bool:
    """Конвертация в 16:9 с размытым фоном (любой исходный формат)."""
    cmd = [
        "ffmpeg", "-y", "-i", str(input_path),
        "-filter_complex",
        "[0:v]split=2[orig][fb];"
        "[fb]scale=1920:-2,crop=1920:1080:(iw-1920)/2:(ih-1080)/2,boxblur=lr=40:lp=4[bg];"
        "[orig]scale=1920:1080:force_original_aspect_ratio=decrease[fg];"
        "[bg][fg]overlay=(main_w-overlay_w)/2:(main_h-overlay_h)/2,setsar=1[out]",
        "-map", "[out]", "-map", "0:a?",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-c:a", "aac", "-strict", "-2",
        str(output_path),
    ]
    try:
        subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=3600)
        return True
    except subprocess.CalledProcessError as e:
        print(f"  Ошибка ffmpeg: {e.stderr[:500] if e.stderr else e}", file=sys.stderr)
        return False
    except FileNotFoundError:
        print("  Ошибка: ffmpeg не найден. Установите FFmpeg и добавьте в PATH.", file=sys.stderr)
        return False
    except subprocess.TimeoutExpired:
        print("  Таймаут (1 ч).", file=sys.stderr)
        return False


def main():
    INPUT_DIR.mkdir(exist_ok=True)
    OUTPUT_DIR.mkdir(exist_ok=True)

    videos = find_videos(INPUT_DIR)
    if not videos:
        print(f"В папке {INPUT_DIR} нет видеофайлов.")
        return 0

    print(f"Найдено видео: {len(videos)}")
    ok = 0
    for inp in videos:
        out = OUTPUT_DIR / inp.name
        print(f"  {inp.name} -> {out.name} ... ", end="", flush=True)
        if run_ffmpeg(inp, out):
            print("OK")
            ok += 1
        else:
            print("FAIL")
    print(f"Готово: {ok}/{len(videos)}")
    return 0 if ok == len(videos) else 1


if __name__ == "__main__":
    sys.exit(main())
