
import os

from PIL import Image, ImageChops

from lib.getter import ImgGetter

Image.MAX_IMAGE_PIXELS = 1000000000


class ImgEditor:

    def __init__(self, op, path, reverse):
        self.op = op
        self.path = path
        self.reverse = reverse
        self.error = []
        self.count = 0

    @staticmethod
    def trim(image_file):
        """空白部分を切り取る"""
        try:
            with Image.open(image_file) as im:
                bg = Image.new(im.mode, im.size, im.getpixel((0, 0)))
                diff = ImageChops.difference(im, bg)
                diff = ImageChops.add(diff, diff, 2.0, -100)
                bbox = diff.getbbox()
                if bbox:
                    return im.crop(bbox)
                return im.copy()
        except Exception:
            return f'Image open error: failed to open {image_file}'

    @staticmethod
    def rotate(image_file):
        """上下反転させる"""
        try:
            with Image.open(image_file) as im:
                return im.rotate(180)
        except Exception:
            return f'Image open error: failed to open {image_file}'

    @staticmethod
    def _crop_half(image_file, *, right_to_left=True):
        """左右で切り分ける共通処理"""
        try:
            with Image.open(image_file) as im:
                if im.mode == 'RGBA' or 'transparency' in im.info:
                    if im.mode != 'RGBA':
                        im = im.convert('RGBA')
                    bbox = im.getbbox()
                    if bbox:
                        im = im.crop(bbox)
                    im = im.convert('RGB')
                left_image = im.crop((0, 0, im.width // 2, im.height))
                right_image = im.crop((im.width // 2, 0, im.width, im.height))
                if right_to_left:
                    return right_image, left_image
                return left_image, right_image
        except Exception:
            return f'Image open error: failed to open {image_file}', None

    @staticmethod
    def crop_half_right(image_file):
        """
        左右で切り分ける
        ※右綴じ用（右→左の順）
        """
        return ImgEditor._crop_half(image_file, right_to_left=True)

    @staticmethod
    def crop_half_left(image_file):
        """
        左右で切り分ける
        ※左綴じ用（左→右の順）
        """
        return ImgEditor._crop_half(image_file, right_to_left=False)

    @staticmethod
    def resize_half(image_file):
        """解像度を半分にする"""
        try:
            with Image.open(image_file) as im:
                return im.resize((int(im.width // 2), int(im.height // 2)),
                                 Image.LANCZOS)
        except Exception:
            return f'Image open error: failed to open {image_file}'

    def _get_operation(self):
        """許可された単一出力の画像処理メソッドを返す"""
        operations = {
            'trim': self.trim,
            'rotate': self.rotate,
            'resize_half': self.resize_half,
        }
        if self.op not in operations:
            raise ValueError(f'Unsupported operation: {self.op}')
        return operations[self.op]

    def save_pic(self):
        """
        ファイルを保存する
        エラー件数と成功件数を返す
        """
        images = ImgGetter(self.path).get_imagefiles(reverse=self.reverse)
        if self.op in ('crop_half_right', 'crop_half_left'):
            crop_func = (self.crop_half_right
                         if self.op == 'crop_half_right'
                         else self.crop_half_left)
            for x, i in enumerate(images):
                im1, im2 = crop_func(i)
                if type(im1) is str:
                    self.error.append(im1)
                    continue
                self.count += 1
                name = os.path.basename(i)
                stem, ext = os.path.splitext(name)
                im1.save(os.path.join(self.path, 'tmp', f'{stem}-1{ext}'))
                im2.save(os.path.join(self.path, 'tmp', f'{stem}-2{ext}'))
        else:
            operation = self._get_operation()
            for x, i in enumerate(images):
                im = operation(i)
                if type(im) is str:
                    self.error.append(im)
                    continue
                self.count += 1
                name = os.path.basename(i)
                save_path = os.path.join(self.path, 'tmp', name)
                im.save(save_path)
        return self.error, self.count

    def save_pic_yield(self):
        """
        ファイルを保存する
        保存先のpathを返す
        """
        images = ImgGetter(self.path).get_imagefiles(reverse=self.reverse)
        if self.op in ('crop_half_right', 'crop_half_left'):
            crop_func = (self.crop_half_right
                         if self.op == 'crop_half_right'
                         else self.crop_half_left)
            # 1枚を左右2ページに分割するため、連番の増分を2とする
            step = 2
            # ファイル名ソート順を保つための連番ゼロ埋め桁数（最低3桁）
            width = max(3, len(str(len(images) * step)))
            for x, i in enumerate(images):
                im1, im2 = crop_func(i)
                if type(im1) is str:
                    yield im1
                    continue
                name = os.path.basename(i)
                save_path = os.path.join(self.path, 'tmp', name)
                im1.save(os.path.join(self.path, 'tmp', f'{x * step:0{width}d}-{name}'))
                im2.save(os.path.join(self.path, 'tmp', f'{x * step + 1:0{width}d}-{name}'))
                yield save_path
        else:
            operation = self._get_operation()
            for i in images:
                im = operation(i)
                if type(im) is str:
                    yield im
                    continue
                name = os.path.basename(i)
                save_path = os.path.join(self.path, 'tmp', name)
                im.save(save_path)
                yield save_path
