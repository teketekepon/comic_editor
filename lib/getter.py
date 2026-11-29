
from pathlib import Path

from PIL import Image


class ImgGetter:
    # 対象とする画像ファイルの拡張子（小文字で比較）
    IMAGE_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.webp'}

    def __init__(self, path):
        self.path = path

    def _iter_image_paths(self, *, recursive=False):
        """フォルダから画像ファイルパスを取得するジェネレータ"""
        base = Path(self.path)
        if not base.is_dir():
            return
        entries = base.rglob('*') if recursive else base.iterdir()
        for entry in entries:
            if entry.is_file() and entry.suffix.lower() in self.IMAGE_EXTENSIONS:
                yield str(entry)

    def get_imagefile(self, i, *, recursive=False):
        """指定したインデックスの画像ファイルパスを取得する"""
        images = self.get_imagefiles(recursive=recursive)
        try:
            return images[i]
        except IndexError:
            return None

    def get_imagefiles(self, *, recursive=False, reverse=False):
        """フォルダから画像ファイルパスのリストを取得する"""
        return sorted(self._iter_image_paths(recursive=recursive),
                      reverse=reverse)

    def generator_imagefiles(self):
        """フォルダから画像ファイルパスを取得するジェネレータ"""
        yield from self._iter_image_paths(recursive=False)

    def generator_images(self):
        """フォルダ内の画像ファイルからImageオブジェクトを生成するジェネレータ"""
        for x in self.generator_imagefiles():
            try:
                yield Image.open(x)
            except Exception:
                print(f'Image open error: failed to open "{x}"')
                continue
