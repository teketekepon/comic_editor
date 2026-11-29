
import tkinter.ttk as ttk
import tkinter as tk
from tkinter import filedialog
import threading
import os

from lib.editor import ImgEditor
from lib.viewer import ImgViewer


class App(ttk.Frame):
    # プルダウン表示名と内部処理名の対応表
    OPERATIONS = {
        '余白切り取り': 'trim',
        '上下反転': 'rotate',
        '左右分割（右綴じ）': 'crop_half_right',
        '左右分割（左綴じ）': 'crop_half_left',
        '解像度を半分にする': 'resize_half',
    }

    def __init__(self, master=None):
        super().__init__(master)
        self.master.title('画像加工')
        self.img = None
        self.num = 0
        self.op = tk.StringVar(value='')
        self.path = tk.StringVar(value='')
        self.reverse = tk.BooleanVar()
        self.create_mainframe()
        self.create_selectdirectory()
        self.create_selectbox()
        self.create_textbox()
        self.imcanvas = tk.Canvas(self.master, bg='white')

    def create_mainframe(self):
        """メインフレームを作成する"""
        self.mainframe = ttk.Frame(self.master, height=1, width=30)
        self.button = ttk.Button(self.mainframe, text='Start',
                                 command=self.main)
        self.button.grid(column=0, row=0)
        ttk.Button(self.mainframe, text='プレビュー',
                   command=lambda: self.put_image(0)).grid(column=1, row=0)
        ttk.Button(self.mainframe, text='戻る',
                   command=lambda: self.put_image(self.num-1)
                   ).grid(column=2, row=0)
        ttk.Button(self.mainframe, text='次へ',
                   command=lambda: self.put_image(self.num+1)
                   ).grid(column=3, row=0)
        self.mainframe.grid(column=0, row=0)

    def create_selectdirectory(self):
        """フォルダ選択用のフレームを作成する"""
        self.select_directory = ttk.Frame(self.master)
        ttk.Label(self.select_directory, text='フォルダー→').grid(column=0, row=0)
        ttk.Entry(self.select_directory, textvariable=self.path,
                  width=40).grid(column=1, row=0)
        ttk.Button(self.select_directory, text='参照',
                   command=self.ask).grid(column=2, row=0)
        self.select_directory.grid(column=0, row=1)

    def create_selectbox(self):
        """処理選択用のフレームを作成する"""
        self.selectbox = ttk.Frame(self.master, height=1, width=40)
        ttk.Label(self.selectbox, text='処理を選んでください→').grid(column=0, row=0)
        self.combo = ttk.Combobox(self.selectbox, state='readonly',
                                  textvariable=self.op, width=22)
        self.combo['values'] = tuple(self.OPERATIONS.keys())
        self.combo.current(0)
        self.combo.grid(column=1, row=0)
        tk.Checkbutton(self.selectbox, variable=self.reverse,
                       text='ファイル名を逆順にする').grid(column=2, row=0)
        self.selectbox.grid(column=0, row=2)

    def create_textbox(self):
        """結果表示用のテキストボックスを作成する"""
        self.textframe = tk.Frame(self.master, height=10, width=40)
        self.result = tk.Text(self.textframe, font=('MeiryoUI', 9),
                              height=5, width=30)
        self.result.insert('1.0', 'ここに結果が表示されます')
        self.result.configure(state='disabled')
        self.scrollbar = ttk.Scrollbar(self.textframe, orient=tk.VERTICAL,
                                       command=self.result.yview)
        self.result['yscrollcommand'] = self.scrollbar.set
        self.result.grid(column=0, row=0)
        self.scrollbar.grid(column=1, row=0)
        self.textframe.grid(column=3, row=0, rowspan=3)

    def ask(self):
        """フォルダ選択ダイアログを表示し、選択されたフォルダパスをpathに設定する"""
        idir = os.path.abspath(os.path.dirname(__file__))
        selected = filedialog.askdirectory(initialdir=idir)
        if selected:
            self.path.set(selected)

    def add_text(self, text):
        """テキストボックスに追記する"""
        self.result.configure(state='normal')
        self.result.insert('end', '\n' + text)
        self.result.configure(state='disabled')

    def new_text(self, text):
        """テキストボックスの内容を置き換える"""
        self.result.configure(state='normal')
        self.result.delete('1.0', 'end')
        self.result.insert('1.0', text)
        self.result.configure(state='disabled')

    def _get_selected_op(self):
        """プルダウンで選択された処理の内部処理名を返す"""
        return self.OPERATIONS[self.op.get()]

    def put_image(self, i):
        """指定したインデックスの画像を表示する"""
        if i < 0:
            return
        path = self.path.get()
        op = self._get_selected_op()
        img, name = ImgViewer(path, op).create(i)
        if img is not None:
            self.num = i
            self.img = img
            self.imcanvas.delete('all')
            self.imcanvas.configure(width=self.img.width(),
                                    height=self.img.height())
            self.imcanvas.create_image((self.img.width()//2),
                                       (self.img.height()//2), image=self.img)
            self.imcanvas.grid(column=0, row=3, rowspan=4, columnspan=4)
            self.new_text(name)
        else:
            self.imcanvas.delete('all')
            self.imcanvas.grid_forget()
            self.new_text(name)

    def _run_on_ui(self, callback, *args):
        """UIスレッドでcallbackを実行する"""
        try:
            self.after(0, callback, *args)
        except tk.TclError:
            pass

    def _reset_button(self):
        """ボタンを元の状態に戻す"""
        self.button.configure(text='Start', state='normal')

    def main(self):
        """入力パスを検証し、画像処理用のワーカースレッドを起動する"""
        path = self.path.get().strip()
        if not path:
            self.new_text('フォルダーを選択してください')
            return
        if not os.path.isdir(path):
            self.new_text(f'フォルダーが存在しません:\n{path}')
            return
        reverse = self.reverse.get()
        op = self._get_selected_op()
        self.button.configure(text='処理中', state='disabled')
        th = threading.Thread(
            target=self.func,
            args=(path, op, reverse),
            daemon=True,
        )
        th.start()

    def func(self, path, op, reverse):
        """ワーカースレッド上で画像処理を実行し、進捗と結果をUIへ反映する"""
        try:
            os.makedirs(os.path.join(path, 'tmp'), exist_ok=True)
            for x in ImgEditor(op, path, reverse).save_pic_yield():
                self._run_on_ui(self.new_text, x)
            self._run_on_ui(self.add_text, '========完了========')
        except Exception as e:
            self._run_on_ui(self.add_text, f'エラーが発生しました:\n{e}')
        finally:
            self._run_on_ui(self._reset_button)


if __name__ == '__main__':
    root = tk.Tk()
    app = App(master=root)
    app.mainloop()
