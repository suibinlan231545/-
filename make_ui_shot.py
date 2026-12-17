# -*- coding: utf-8 -*-
"""生成界面截图（需要真实桌面会话；Linux 无桌面时可用 xvfb-run）：
    xvfb-run -a -s "-screen 0 1400x900x24" python make_ui_shot.py
输出：docs/fig_ui.png
"""

import os
import sys
import time
import subprocess

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)

import tkinter as tk
from PIL import Image, ImageGrab

import gui_app

OUT = os.path.join(BASE, 'docs', 'fig_ui.png')


def main():
    root = tk.Tk()
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    app = gui_app.FashionApp(root, preview=True)
    root.geometry('1280x820+40+30')
    root.lift()
    try:
        root.attributes('-topmost', True)
    except Exception:
        pass
    root.update()

    # 等布局和预览图加载稳定
    for _ in range(10):
        root.update()
        time.sleep(0.2)

    x = root.winfo_rootx()
    y = root.winfo_rooty()
    w = root.winfo_width()
    h = root.winfo_height()

    if sys.platform.startswith('win'):
        img = ImageGrab.grab(bbox=(x - 1, y - 1, x + w + 1, y + h + 1))
    else:
        tmp = '/tmp/_ui_screen.png'
        subprocess.run(['import', '-window', 'root', tmp], check=True)
        shot = Image.open(tmp).convert('RGB')
        left = max(0, x - 1)
        top = max(0, y - 1)
        right = min(shot.width, x + w + 1)
        bottom = min(shot.height, y + h + 1)
        img = shot.crop((left, top, right, bottom))

    img.save(OUT)
    print('saved', OUT, img.size)
    app.on_close()


if __name__ == '__main__':
    main()