import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pypdf import PdfWriter
import threading

class PDFMergerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PDF Integration Tool")
        self.root.geometry("500x250")
        self.root.resizable(False, False)

        # UI 스타일 설정
        style = ttk.Style()
        style.configure("TButton", padding=6, font=('Helvetica', 10))
        style.configure("TLabel", font=('Helvetica', 10))

        # 메인 프레임
        main_frame = ttk.Frame(root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 제목
        self.label = ttk.Label(main_frame, text="통합할 PDF 파일이 있는 폴더를 선택하세요.")
        self.label.pack(pady=(0, 20))

        # 폴더 선택 버튼
        self.select_btn = ttk.Button(main_frame, text="폴더 선택", command=self.select_folder)
        self.select_btn.pack(pady=5)

        # 진행바
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(main_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill=tk.X, pady=20)
        
        # 상태 메시지
        self.status_label = ttk.Label(main_frame, text="대기 중...")
        self.status_label.pack()

    def select_folder(self):
        folder_selected = filedialog.askdirectory()
        if folder_selected:
            self.process_pdfs(folder_selected)

    def process_pdfs(self, folder_path):
        # UI 비활성화
        self.select_btn.config(state=tk.DISABLED)
        self.status_label.config(text="PDF 스캔 중...")
        
        # 별도 스레드에서 작업 실행 (GUI 프리징 방지)
        thread = threading.Thread(target=self.merge_logic, args=(folder_path,))
        thread.start()

    def merge_logic(self, folder_path):
        try:
            # PDF 파일 리스트 확보
            pdf_files = [f for f in os.listdir(folder_path) if f.lower().endswith('.pdf')]
            pdf_files.sort() # 파일명 순으로 정렬

            if not pdf_files:
                self.root.after(0, lambda: messagebox.showwarning("경고", "선택한 폴더에 PDF 파일이 없습니다."))
                self.root.after(0, self.reset_ui)
                return

            # 결과 폴더 생성
            output_folder = os.path.join(folder_path, "merged")
            if not os.path.exists(output_folder):
                os.makedirs(output_folder)

            output_path = os.path.join(output_folder, "PDF_merged.pdf")
            
            writer = PdfWriter()
            total_files = len(pdf_files)

            for i, filename in enumerate(pdf_files):
                file_path = os.path.join(folder_path, filename)
                # 화질 저하 없이 원본 스트림 병합
                writer.append(file_path)
                
                # 진행률 업데이트
                progress = ((i + 1) / total_files) * 100
                self.root.after(0, self.update_progress, progress, f"처리 중: {filename} ({i+1}/{total_files})")

            # 파일 저장
            self.root.after(0, self.status_label.config, {"text": "파일 저장 중..."})
            with open(output_path, "wb") as f:
                writer.write(f)
            writer.close()

            # 완료 알림
            self.root.after(0, self.status_label.config, {"text": "완료!"})
            self.root.after(0, self.show_success_and_exit, output_folder, output_path)
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("오류", f"작업 중 오류가 발생했습니다: {str(e)}"))
        
        finally:
            self.root.after(0, self.reset_ui)

    def show_success_and_exit(self, output_folder, output_path):
        messagebox.showinfo("완료", f"PDF 통합이 완료되었습니다!\n결과물 폴더를 엽니다.\n저장 위치: {output_path}")
        os.startfile(output_folder)
        self.root.destroy()

    def update_progress(self, value, text):
        self.progress_var.set(value)
        self.status_label.config(text=text)

    def reset_ui(self):
        self.select_btn.config(state=tk.NORMAL)
        self.progress_var.set(0)
        self.status_label.config(text="대기 중")

if __name__ == "__main__":
    root = tk.Tk()
    app = PDFMergerApp(root)
    root.mainloop()
