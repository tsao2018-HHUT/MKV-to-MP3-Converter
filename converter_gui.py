# -----------------------------------------------------------------------------
# MKV 轉 MP3 批次轉換工具 (最終版 v2.0 - FFmpeg 直驅 + 可攜式)
# -----------------------------------------------------------------------------
import os
import sys # 導入 sys 模組，用於判斷程式路徑
import tkinter as tk
from tkinter import filedialog, scrolledtext, messagebox
import threading
import subprocess # 使用標準函式庫來直接呼叫 FFmpeg

def batch_convert_mkv_to_mp3(input_folder, output_folder, status_widget):
    """
    【最終版本】使用 FFmpeg 直接轉換，並能自動尋找捆綁的 ffmpeg.exe。
    """
    def log_message(message):
        """安全地將日誌訊息插入到 GUI 的文字框中"""
        status_widget.insert(tk.END, message + "\n")
        status_widget.see(tk.END)
        status_widget.update_idletasks()

    log_message("--- 開始轉換任務 (FFmpeg 直驅可攜版) ---")
    
    # --- 智慧尋找 FFmpeg 執行檔路徑 (核心邏輯) ---
    try:
        # 判斷程式是否被 PyInstaller 打包成 .exe
        if getattr(sys, 'frozen', False):
            # 如果是 .exe，基礎路徑就是 .exe 所在的資料夾
            base_path = os.path.dirname(sys.executable)
        else:
            # 如果是作為 .py 腳本執行，基礎路徑就是腳本所在的資料夾
            base_path = os.path.dirname(os.path.abspath(__file__))
        
        # 組成 ffmpeg.exe 的完整預期路徑
        ffmpeg_path = os.path.join(base_path, "ffmpeg.exe")

        # 檢查捆綁的 ffmpeg.exe 是否存在
        if not os.path.exists(ffmpeg_path):
            # 如果不存在，則退回使用系統環境變數中的 'ffmpeg'
            log_message("提示：未在程式目錄找到 ffmpeg.exe，將嘗試使用系統環境變數中的 FFmpeg。")
            ffmpeg_path = "ffmpeg"
        else:
            log_message(f"提示：已找到捆綁的 FFmpeg: {ffmpeg_path}")

    except Exception as e:
        log_message(f"尋找 FFmpeg 路徑時出錯: {e}")
        ffmpeg_path = "ffmpeg" # 如果出錯，依然退回使用系統指令

    # --- 批次處理檔案 ---
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
        log_message(f"已建立輸出資料夾: {output_folder}")

    found_mkv = False
    for filename in os.listdir(input_folder):
        if filename.lower().endswith(".mkv"):
            found_mkv = True
            input_path = os.path.join(input_folder, filename)
            output_filename = os.path.splitext(filename)[0] + ".mp3"
            output_path = os.path.join(output_folder, output_filename)

            log_message(f"正在處理: {filename} ...")

            try:
                command = [
                    ffmpeg_path,
                    "-i", input_path,
                    "-vn",          # 去除影片
                    "-q:a", "0",    # MP3 最高品質
                    "-map", "a",    # 僅擷取音訊流
                    "-y",           # 若輸出檔案已存在則覆蓋
                    output_path
                ]
                
                # 在背景執行指令，不顯示黑色的命令提示字元視窗 (僅 Windows 有效)
                si = subprocess.STARTUPINFO()
                si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                
                subprocess.run(command, check=True, startupinfo=si)
                
                log_message(f"成功 -> {output_filename}")

            except FileNotFoundError:
                log_message("嚴重錯誤：找不到 ffmpeg 指令。")
                messagebox.showerror("FFmpeg 錯誤", "找不到 ffmpeg.exe。\n\n請確認 ffmpeg.exe 檔案與您的主程式放在同一個資料夾，或是您已將 FFmpeg 安裝並設定到系統 PATH 環境變數。")
                return
                
            except subprocess.CalledProcessError:
                log_message(f"錯誤：FFmpeg 處理 {filename} 失敗，可能檔案已損毀或格式不支援。")
            except Exception as e:
                log_message(f"發生未知錯誤：{e}")

    if not found_mkv:
        log_message("在來源資料夾中沒有找到任何 .mkv 檔案。")
    
    log_message("--- 所有任務完成 ---")
    messagebox.showinfo("完成", "所有 MKV 檔案都已處理完畢！")


class ConverterApp(tk.Tk):
    """應用程式的圖形介面"""
    def __init__(self):
        super().__init__()
        self.title("MKV 轉 MP3 批次轉換工具 (最終可攜版)")
        self.geometry("600x450")

        main_frame = tk.Frame(self, padx=15, pady=15)
        main_frame.pack(fill=tk.BOTH, expand=True)

        folder_frame = tk.LabelFrame(main_frame, text="路徑設定", padx=10, pady=10)
        folder_frame.pack(fill=tk.X, expand=True)

        self.source_label = tk.Label(folder_frame, text="來源資料夾 (MKV):")
        self.source_label.grid(row=0, column=0, sticky="w", pady=2)
        
        self.source_path = tk.StringVar()
        self.source_entry = tk.Entry(folder_frame, textvariable=self.source_path, width=50)
        self.source_entry.grid(row=1, column=0, sticky="ew")

        self.source_button = tk.Button(folder_frame, text="選擇...", command=self.select_source_folder)
        self.source_button.grid(row=1, column=1, padx=(5, 0))

        self.target_label = tk.Label(folder_frame, text="目標資料夾 (MP3):")
        self.target_label.grid(row=2, column=0, sticky="w", pady=2)

        self.target_path = tk.StringVar()
        self.target_entry = tk.Entry(folder_frame, textvariable=self.target_path, width=50)
        self.target_entry.grid(row=3, column=0, sticky="ew")

        self.target_button = tk.Button(folder_frame, text="選擇...", command=self.select_target_folder)
        self.target_button.grid(row=3, column=1, padx=(5, 0))
        
        folder_frame.grid_columnconfigure(0, weight=1)

        control_frame = tk.Frame(main_frame)
        control_frame.pack(fill=tk.BOTH, expand=True, pady=(15, 0))

        self.start_button = tk.Button(control_frame, text="開始轉換", bg="#4CAF50", fg="white", font=("Arial", 12, "bold"), command=self.start_conversion_thread)
        self.start_button.pack(pady=(0, 10), fill=tk.X)

        self.status_box = scrolledtext.ScrolledText(control_frame, height=10, state='normal', wrap=tk.WORD, bg="#f0f0f0")
        self.status_box.pack(fill=tk.BOTH, expand=True)

    def select_source_folder(self):
        folder_selected = filedialog.askdirectory()
        if folder_selected:
            self.source_path.set(folder_selected)
            if not self.target_path.get():
                self.target_path.set(os.path.join(folder_selected, "MP3_Output"))

    def select_target_folder(self):
        folder_selected = filedialog.askdirectory()
        if folder_selected:
            self.target_path.set(folder_selected)

    def start_conversion_thread(self):
        source = self.source_path.get()
        target = self.target_path.get()
        if not source or not target:
            messagebox.showwarning("警告", "請先選擇來源資料夾和目標資料夾！")
            return
        
        self.status_box.delete('1.0', tk.END)
        self.start_button.config(state="disabled", text="轉換中...")
        threading.Thread(target=self.run_conversion, args=(source, target), daemon=True).start()

    def run_conversion(self, source, target):
        batch_convert_mkv_to_mp3(source, target, self.status_box)
        self.start_button.config(state="normal", text="開始轉換")

if __name__ == "__main__":
    app = ConverterApp()
    app.mainloop()