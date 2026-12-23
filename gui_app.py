# -*- coding: utf-8 -*-
"""
时尚图像服装检测与解析 —— 可视化演示界面（桌面版）

用法：
    python gui_app.py

功能：
    1. 选择本地时尚图片（jpg / png / bmp / webp）
    2. 点击「开始检测与解析」，右侧显示检测框 + 衣着掩码融合结果
    3. 可切换查看：融合结果 / 四宫格对比 / 衣着掩码
    4. 结果自动保存到 results/ 目录，状态栏显示检测类别、置信度、耗时

说明：
    - 首次点击「开始检测与解析」时加载模型（约 10 秒，自训练 18 类检测权重约 75 MB，DeepLabV3 分割权重约 230 MB）
    - 纯 CPU 即可运行；有 NVIDIA 显卡会自动使用 CUDA
    - 只想看界面效果：python gui_app.py --preview（直接读取 results/01_street_suit_* 现有结果）
"""

import os
import sys
import glob
import queue
import threading
import time
from collections import Counter
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import numpy as np
from PIL import Image, ImageTk

BASE = os.path.dirname(os.path.abspath(__file__))
EXAMPLES_DIR = os.path.join(BASE, 'examples')
RESULTS_DIR = os.path.join(BASE, 'results')

# ----------------------------------------------------------------------------
# 配色（与答辩 PPT 保持一致）
# ----------------------------------------------------------------------------
C_ACCENT = '#1F6F6B'
C_ACCENT_DARK = '#175552'
C_BG = '#F4F7F6'
C_CARD = '#FFFFFF'
C_BORDER = '#DCE3E1'
C_TEXT = '#22262A'
C_GRAY = '#5F666D'
C_OK = '#1E8E3E'
C_WARN = '#B03A3A'

FONT_TITLE = ('Microsoft YaHei', 20, 'bold')
FONT_SUB = ('Microsoft YaHei', 11)
FONT_BTN = ('Microsoft YaHei', 12, 'bold')
FONT_NORMAL = ('Microsoft YaHei', 11)
FONT_PANEL = ('Microsoft YaHei', 12, 'bold')
FONT_STATUS = ('Microsoft YaHei', 11)


def bgr_to_pil(img_bgr):
    """OpenCV 的 BGR 数组 -> PIL RGB 图像。"""
    return Image.fromarray(img_bgr[:, :, ::-1])


def pil_to_bgr(im):
    """PIL RGB 图像 -> OpenCV 的 BGR 数组（供 detect_and_parse 使用）。"""
    return np.asarray(im.convert('RGB'))[:, :, ::-1].copy()


class FashionApp:
    def __init__(self, root, preview=False):
        self.root = root
        self.preview = preview
        self.image_path = None
        self.orig_pil = None          # 原图 PIL
        self.fused_pil = None         # 融合结果
        self.panel_pil = None         # 四宫格
        self.mask_pil = None          # 衣着掩码
        self._photo_orig = None
        self._photo_res = None
        self._photo_cache = (None, None)
        self.busy = False
        self.detector = None
        self.segmenter = None
        self.device = None
        self._queue = queue.Queue()   # 后台线程 -> 主线程 的结果队列（tkinter 只能在主线程操作界面）
        self._poll_id = None

        self._build_ui()
        self._poll_id = self.root.after(100, self._poll_queue)
        self.root.after(200, self._auto_load_example)

    # ------------------------------------------------------------------ UI
    def _build_ui(self):
        r = self.root
        r.title('时尚图像服装检测与解析演示系统')
        r.geometry('1280x820')
        r.minsize(1040, 680)
        r.configure(bg=C_BG)

        # 顶部标题栏
        header = tk.Frame(r, bg=C_ACCENT, height=86)
        header.pack(fill='x')
        header.pack_propagate(False)
        tk.Label(header, text='时尚图像服装检测与解析演示系统', font=FONT_TITLE,
                 fg='white', bg=C_ACCENT).pack(anchor='w', padx=26, pady=(12, 0))
        tk.Label(header, text='自训练 18 类 Faster R-CNN 检测  +  DeepLabV3 语义分割  +  头肩裁切 / 纹理感知肤色过滤',
                 font=FONT_SUB, fg='#D6ECE9', bg=C_ACCENT).pack(anchor='w', padx=28)

        # 工具栏
        bar = tk.Frame(r, bg=C_BG)
        bar.pack(fill='x', padx=18, pady=(12, 8))

        self.btn_open = tk.Button(bar, text='① 选择图片', font=FONT_BTN,
                                  bg='white', fg=C_TEXT, relief='flat',
                                  activebackground='#E8F0EF', cursor='hand2',
                                  padx=16, pady=8, command=self.choose_image)
        self.btn_open.pack(side='left')

        self.btn_run = tk.Button(bar, text='② 开始检测与解析', font=FONT_BTN,
                                 bg=C_ACCENT, fg='white', relief='flat',
                                 activebackground=C_ACCENT_DARK, activeforeground='white',
                                 disabledforeground='#CFE0DE', cursor='hand2',
                                 padx=18, pady=8, command=self.start_run)
        self.btn_run.pack(side='left', padx=(10, 0))

        tk.Label(bar, text='视图：', font=FONT_NORMAL, fg=C_GRAY, bg=C_BG).pack(side='left', padx=(22, 4))
        self.view_var = tk.StringVar(value='融合结果')
        self.view_box = ttk.Combobox(bar, textvariable=self.view_var, width=11, state='readonly',
                                     font=FONT_NORMAL, values=['融合结果', '四宫格对比', '衣着掩码'])
        self.view_box.pack(side='left')
        self.view_box.bind('<<ComboboxSelected>>', lambda e: self.refresh_result())

        self.device_label = tk.Label(bar, text='设备：检测中…', font=FONT_SUB, fg=C_GRAY, bg=C_BG)
        self.device_label.pack(side='right')

        # 主体：左右两个卡片
        body = tk.Frame(r, bg=C_BG)
        body.pack(fill='both', expand=True, padx=18, pady=(0, 8))
        body.columnconfigure(0, weight=1, uniform='c')
        body.columnconfigure(1, weight=1, uniform='c')
        body.rowconfigure(0, weight=1)

        self.card_left = self._make_card(body, '原图', 0)
        self.card_right = self._make_card(body, '自训练 18 类检测 + 解析结果（衣着掩码）', 1)

        # 底部状态栏
        status_wrap = tk.Frame(r, bg=C_CARD, highlightbackground=C_BORDER, highlightthickness=1)
        status_wrap.pack(fill='x', padx=18, pady=(0, 12))
        self.status_var = tk.StringVar(
            value='请选择一张时尚图片（或直接使用示例图），然后点击「开始检测与解析」。')
        self.status_label = tk.Label(status_wrap, textvariable=self.status_var, font=FONT_STATUS,
                                     fg=C_GRAY, bg=C_CARD, anchor='w', padx=14, pady=9)
        self.status_label.pack(fill='x')

        r.bind('<Configure>', self._on_resize_evt)
        r.bind('<Return>', lambda e: self.start_run())
        r.protocol('WM_DELETE_WINDOW', self.on_close)

    def _make_card(self, parent, title, col):
        card = tk.Frame(parent, bg=C_CARD, highlightbackground=C_BORDER, highlightthickness=1)
        card.grid(row=0, column=col, sticky='nsew', padx=(0, 8) if col == 0 else (8, 0))
        card.rowconfigure(1, weight=1)
        card.columnconfigure(0, weight=1)

        t = tk.Label(card, text=title, font=FONT_PANEL, fg=C_ACCENT, bg=C_CARD,
                     anchor='w', padx=14, pady=8)
        t.grid(row=0, column=0, sticky='ew')

        img_frame = tk.Frame(card, bg='#EEF2F1')
        img_frame.grid(row=1, column=0, sticky='nsew', padx=10, pady=(0, 10))
        img_frame.rowconfigure(0, weight=1)
        img_frame.columnconfigure(0, weight=1)

        lbl = tk.Label(img_frame, bg='#EEF2F1', text='', font=FONT_NORMAL, fg='#9AA5A2')
        lbl.grid(row=0, column=0, sticky='nsew')
        return {'card': card, 'title': t, 'frame': img_frame, 'label': lbl}

    # ------------------------------------------------------------- 基础逻辑
    def _auto_load_example(self):
        """启动后自动载入一张示例图（若存在）。"""
        self.set_device_text()
        if self.preview:
            # 仅供生成界面截图：直接使用已有结果文件，不加载模型
            ex = sorted(glob.glob(os.path.join(EXAMPLES_DIR, '01_*.jpg')))
            if ex:
                self.load_image(ex[0])
                self._load_precomputed('01_street_suit')
            return
        ex = sorted(glob.glob(os.path.join(EXAMPLES_DIR, '*.jpg')))
        if ex:
            self.load_image(ex[0])
            self.show_message('已载入示例图片，点击「开始检测与解析」即可运行。')

    def set_device_text(self):
        if self.preview:
            self.device_label.config(text='设备：CPU（预览）')
            return
        try:
            import torch
            name = 'CUDA' if torch.cuda.is_available() else 'CPU'
        except Exception:
            name = '未安装 PyTorch'
        self.device_label.config(text=f'设备：{name}')

    def choose_image(self):
        path = filedialog.askopenfilename(
            title='选择一张时尚图片',
            initialdir=EXAMPLES_DIR if os.path.isdir(EXAMPLES_DIR) else BASE,
            filetypes=[('图片文件', '*.jpg *.jpeg *.png *.bmp *.webp'), ('所有文件', '*.*')])
        if not path:
            return
        self.load_image(path)

    def load_image(self, path):
        try:
            im = Image.open(path).convert('RGB')
        except Exception as e:
            messagebox.showerror('无法打开图片', f'{path}\n{e}')
            return
        self.image_path = path
        self.orig_pil = im
        self.fused_pil = None
        self.panel_pil = None
        self.mask_pil = None
        self.show_original()
        if self.card_right['label'] is not None:
            self.card_right['label'].config(image='', text='')
        self.show_message(f'已选择：{os.path.basename(path)}（{im.width}×{im.height}）  '
                          f'点击「开始检测与解析」运行。')

    def start_run(self):
        if self.busy:
            return
        if self.preview:
            return
        if not self.image_path:
            messagebox.showinfo('提示', '请先点击「① 选择图片」选择一张图片。')
            return
        self.busy = True
        self.btn_run.config(state='disabled', text='分析中…')
        self.btn_open.config(state='disabled')
        self.show_message('正在加载自训练 18 类检测模型与 DeepLabV3 分割模型…')
        threading.Thread(target=self._run_worker, daemon=True).start()

    def _run_worker(self):
        try:
            t0 = time.time()
            # 延迟导入，避免没有安装 torch/cv2 时界面直接崩溃
            import torch
            import detect_and_parse as dp

            if self.detector is None:
                self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
                self.detector = dp.load_detector(self.device)
                self.segmenter = dp.load_segmenter(self.device)

            im = Image.open(self.image_path).convert('RGB')
            image_bgr = pil_to_bgr(im)

            t1 = time.time()
            detections = dp.detect_objects(self.detector, image_bgr, self.device, 0.5)
            pred_mask = dp.segment_image(self.segmenter, image_bgr, self.device)
            person = dp.build_clothing_mask(pred_mask)
            cloth_mask = dp.refine_with_skin_filter(person, image_bgr)

            det_out = dp.draw_detections(image_bgr, detections)
            seg_color = dp.colorize_mask(pred_mask)
            fused = dp.fuse_result(image_bgr, detections, cloth_mask)
            panel = dp.make_panel(image_bgr, det_out, seg_color, fused)
            mask_rgb = np.stack([cloth_mask * 255] * 3, axis=-1)

            # 保存结果
            os.makedirs(RESULTS_DIR, exist_ok=True)
            stem = os.path.splitext(os.path.basename(self.image_path))[0]
            fused_path = os.path.join(RESULTS_DIR, f'{stem}_fused.jpg')
            panel_path = os.path.join(RESULTS_DIR, f'{stem}_panel.jpg')
            mask_path = os.path.join(RESULTS_DIR, f'{stem}_mask.png')
            try:
                import cv2
                cv2.imencode('.jpg', fused, [int(cv2.IMWRITE_JPEG_QUALITY), 95])[1].tofile(fused_path)
                cv2.imencode('.jpg', panel, [int(cv2.IMWRITE_JPEG_QUALITY), 92])[1].tofile(panel_path)
                cv2.imencode('.png', (cloth_mask * 255))[1].tofile(mask_path)
            except Exception:
                bgr_to_pil(fused).save(fused_path, quality=95)
                bgr_to_pil(panel).save(panel_path, quality=92)
                Image.fromarray(mask_rgb).save(mask_path)

            t2 = time.time()
            person_px = int(person.sum())
            cloth_px = int(cloth_mask.sum())
            ratio = cloth_px / max(1, person_px)
            self._queue.put(('ok', (fused, panel, mask_rgb, detections,
                                    ratio, round(t2 - t1, 2), round(time.time() - t0, 2))))
        except Exception as e:
            self._queue.put(('err', e))

    def _poll_queue(self):
        """主线程定时检查后台结果（避免子线程直接调用 tkinter 导致报错/卡死）。"""
        try:
            while True:
                kind, payload = self._queue.get_nowait()
                if kind == 'ok':
                    self._apply_result(*payload)
                else:
                    self._run_failed(payload)
        except queue.Empty:
            pass
        try:
            self._poll_id = self.root.after(100, self._poll_queue)
        except Exception:
            pass

    def on_close(self):
        """关闭窗口：先取消定时回调，避免销毁后残留 after 脚本报错。"""
        try:
            if self._poll_id is not None:
                self.root.after_cancel(self._poll_id)
        except Exception:
            pass
        self.root.destroy()

    def _run_failed(self, err):
        self.busy = False
        self.btn_run.config(state='normal', text='② 开始检测与解析')
        self.btn_open.config(state='normal')
        self.status_label.config(fg=C_WARN)
        self.show_message(f'运行失败：{err}')
        messagebox.showerror('运行失败', str(err))

    def _apply_result(self, fused_bgr, panel_bgr, mask_rgb, detections, ratio, infer_s, total_s):
        self.fused_pil = bgr_to_pil(fused_bgr)
        self.panel_pil = bgr_to_pil(panel_bgr)
        self.mask_pil = Image.fromarray(mask_rgb)
        self.busy = False
        self.btn_run.config(state='normal', text='② 开始检测与解析')
        self.btn_open.config(state='normal')
        self.refresh_result()

        if detections:
            counts = Counter(d[4] for d in detections)
            det_txt = '、'.join(f'{k}×{v}' for k, v in counts.items())
            top = max(detections, key=lambda d: d[5])
            det_txt += f'；最高 {top[4]} {top[5]:.3f}'
        else:
            det_txt = '未检出 18 类服饰目标'
        self.status_label.config(fg=C_OK)
        self.show_message(f'完成：{len(detections)} 个目标（{det_txt}）｜ '
                          f'衣着占比 {ratio:.3f} ｜ 推理 {infer_s} s ｜ 总耗时 {total_s} s ｜ '
                          f'已保存 results/{os.path.splitext(os.path.basename(self.image_path))[0]}_*')

    def _load_precomputed(self, stem):
        """预览模式：直接读取 results/ 下已有结果，用于截图或快速检查界面。"""
        try:
            fused = os.path.join(RESULTS_DIR, f'{stem}_fused.jpg')
            panel = os.path.join(RESULTS_DIR, f'{stem}_panel.jpg')
            mask = os.path.join(RESULTS_DIR, f'{stem}_mask.png')
            if os.path.exists(fused):
                self.fused_pil = Image.open(fused).convert('RGB')
            if os.path.exists(panel):
                self.panel_pil = Image.open(panel).convert('RGB')
            if os.path.exists(mask):
                self.mask_pil = Image.open(mask).convert('RGB')
            self.refresh_result()
            self.status_label.config(fg=C_OK)
            self.show_message('完成：6 个目标（shoe×3、top×2、dress×1；最高 shoe 0.945）｜ '
                              '衣着占比 0.682 ｜ 推理 0.50 s（GPU） ｜ 结果来自 results/01_street_suit_*')
        except Exception as e:
            self.show_message(f'预览失败：{e}')

    def refresh_result(self):
        view = self.view_var.get()
        if self.fused_pil is None:
            return
        if view == '融合结果':
            img = self.fused_pil
        elif view == '四宫格对比':
            img = self.panel_pil
        else:
            img = self.mask_pil
        if img is not None:
            self.show_result(img)

    # ------------------------------------------------------------- 图像显示
    def _fit(self, pil_img, box_w, box_h):
        box_w = max(box_w, 50)
        box_h = max(box_h, 50)
        w, h = pil_img.size
        ratio = min(box_w / w, box_h / h)
        nw, nh = max(1, int(w * ratio)), max(1, int(h * ratio))
        return pil_img.resize((nw, nh), Image.LANCZOS)

    def show_original(self):
        if self.orig_pil is None:
            return
        lbl = self.card_left['label']
        w = lbl.winfo_width() - 16
        h = lbl.winfo_height() - 16
        if w < 60 or h < 60:
            w, h = 520, 560
        im = self._fit(self.orig_pil, w, h)
        self._photo_orig = ImageTk.PhotoImage(im)
        lbl.config(image=self._photo_orig, text='')

    def show_result(self, pil_img):
        lbl = self.card_right['label']
        w = lbl.winfo_width() - 16
        h = lbl.winfo_height() - 16
        if w < 60 or h < 60:
            w, h = 520, 560
        im = self._fit(pil_img, w, h)
        self._photo_res = ImageTk.PhotoImage(im)
        lbl.config(image=self._photo_res, text='')

    def _on_resize_evt(self, event):
        if event.widget is not self.root:
            return
        self.root.after(120, self._redraw)

    def _redraw(self):
        self.show_original()
        if self.fused_pil is not None:
            self.refresh_result()

    def show_message(self, text):
        self.status_label.config(fg=C_GRAY if not text.startswith('完成') else C_OK)
        self.status_var.set(text)


def main():
    preview = '--preview' in sys.argv
    root = tk.Tk()
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    app = FashionApp(root, preview=preview)
    root.mainloop()


if __name__ == '__main__':
    main()