
from PIL import Image, ImageTk

from lib.getter import ImgGetter
from lib.editor import ImgEditor


class ImgViewer:

    def __init__(self, path, op=None):
        self.op = op
        self.path = path

    def create(self, i):
        """指定したインデックスの画像を取得し(ImageTk.PhotoImage,ファイルパス)のタプルを返す"""
        im_file = ImgGetter(self.path).get_imagefile(i)
        if im_file is None:
            return None, 'Image not found'
        if self.op == 'trim':
            im = ImgEditor.trim(im_file)
        elif self.op == 'rotate':
            im = ImgEditor.rotate(im_file)
        elif self.op == 'crop_half_right':
            im, c2 = ImgEditor.crop_half_right(im_file)
        elif self.op == 'crop_half_left':
            im, c2 = ImgEditor.crop_half_left(im_file)
        elif self.op == 'resize_half':
            im = ImgEditor.resize_half(im_file)
        else:
            try:
                with Image.open(im_file) as src:
                    im = src.copy()
            except Exception:
                return None, f'Image open error: failed to open {im_file}'
        # ImgEditorからエラーメッセージ(str)が返された場合はそのまま返す
        if isinstance(im, str):
            return None, im
        if im.size[0] == 0 or im.size[1] == 0:
            return None, f'Invalid image size: {im_file}'
        # 縦横比でサイズを決めモニターからはみ出さないサイズに調整
        size = max(1, int(800 * (im.size[0] / im.size[1])))
        height = max(1, size * im.size[1] // im.size[0])
        itk = ImageTk.PhotoImage(im.resize((size, height)))
        return itk, im_file
