import cv2
import numpy as np
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import tempfile
import os
import requests
import base64
from PIL import Image, ImageTk

# 百度API密钥
API_KEY = "U92I10G2plEeD13dg539VRiq"
SECRET_KEY = "a9CfMgEU0gV8ZBTNdgU1h7NfDfRcqWFI"


class LicensePlateRecognitionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("车牌识别系统（百度云端OCR）")
        self.root.geometry("800x600")  # 窗口大小
        self.root.resizable(False, False)

        # 初始化变量
        self.image_path = None
        self.result_text = tk.StringVar(value="未识别到车牌")

        # 创建UI布局
        self._create_ui()

    def _create_ui(self):
        # 1. 顶部选择文件按钮
        self.select_btn = ttk.Button(
            self.root, text="选择车牌图片", command=self.select_image
        )
        self.select_btn.pack(pady=10)

        # 2. 图片显示区域
        self.image_frame = ttk.Frame(self.root, width=600, height=400, relief="solid")
        self.image_frame.pack(pady=5)
        self.image_label = ttk.Label(self.image_frame)
        self.image_label.pack(fill="both", expand=True)

        # 3. 识别结果显示
        result_frame = ttk.Frame(self.root)
        result_frame.pack(pady=10, fill="x", padx=50)

        ttk.Label(result_frame, text="识别结果：", font=("微软雅黑", 12)).pack(side="left", padx=5)
        result_label = ttk.Label(
            result_frame, textvariable=self.result_text,
            font=("微软雅黑", 12, "bold"), foreground="red"
        )
        result_label.pack(side="left")

        # 4. 重新识别按钮
        self.recog_btn = ttk.Button(
            self.root, text="重新识别", command=self.recognize_plate, state="disabled"
        )
        self.recog_btn.pack(pady=5)

    def select_image(self):
        """选择图片并预览"""
        file_path = filedialog.askopenfilename(
            title="选择车牌图片",
            filetypes=[("图片文件", "*.jpg *.jpeg *.png *.bmp")]
        )
        if not file_path:
            return

        self.image_path = file_path
        # 预览图片（缩放适配显示区域）
        img = Image.open(file_path)
        img.thumbnail((600, 400))  # 缩放图片
        photo = ImageTk.PhotoImage(img)
        self.image_label.config(image=photo)
        self.image_label.photo = photo  # 防止图片被垃圾回收

        # 启用重新识别按钮
        self.recog_btn.config(state="normal")
        # 触发首次识别
        self.recognize_plate()

    def get_access_token(self):
        """获取百度API Token"""
        try:
            url = f"https://aip.baidubce.com/oauth/2.0/token?grant_type=client_credentials&client_id={API_KEY}&client_secret={SECRET_KEY}"
            response = requests.get(url, timeout=10)
            token = response.json().get("access_token")
            if not token:
                raise Exception(f"Token获取失败：{response.json().get('error_description', '未知错误')}")
            return token
        except Exception as e:
            messagebox.showerror("错误", f"获取Token失败：{str(e)}")
            return None

    def recognize_plate(self):
        """核心识别逻辑"""
        if not self.image_path:
            messagebox.showwarning("提示", "请先选择图片！")
            return

        try:
            # 1. 图片转Base64
            with open(self.image_path, "rb") as f:
                img_base64 = base64.b64encode(f.read()).decode("utf-8")

            # 2. 获取Token
            token = self.get_access_token()
            if not token:
                return

            # 3. 调用百度OCR API
            ocr_url = f"https://aip.baidubce.com/rest/2.0/ocr/v1/license_plate?access_token={token}"
            headers = {"Content-Type": "application/x-www-form-urlencoded"}
            data = {"image": img_base64}

            response = requests.post(ocr_url, headers=headers, data=data, timeout=15)
            result = response.json()

            # 4. 解析结果
            if "error_code" in result:
                raise Exception(f"API调用失败：{result.get('error_msg', '未知错误')}")

            plate_result = "未识别到车牌"
            if "words_result" in result and result["words_result"]:
                plate_info = result["words_result"]
                plate_result = plate_info.get("number", "未识别到车牌")

            # 更新结果显示
            self.result_text.set(plate_result)

        except Exception as e:
            messagebox.showerror("识别失败", f"错误原因：{str(e)}")
            self.result_text.set("识别失败")


if __name__ == "__main__":
    # 启动桌面程序
    root = tk.Tk()
    app = LicensePlateRecognitionApp(root)
    root.mainloop()
