# comic_editor

フォルダ内のコミック画像を一括加工・プレビューできる Python (Tkinter) 製デスクトップアプリです。

## 主な機能

- **対象拡張子**: `.png`, `.jpg`, `.jpeg`, `.webp`（大文字・小文字を区別しません）
- **加工モード**:
  - `trim`: 周囲の余白部分を自動で切り取る
  - `rotate`: 画像を 180 度回転（上下反転）する
  - `crop_half`: 見開き画像を左右 2 ページに分割する（右綴じ順：右→左、連番ゼロ埋め付きで保存）
  - `crop_half_left`: 見開き画像を左右 2 ページに分割する（左綴じ順：左→右、連番ゼロ埋め付きで保存）
  - `resize_half`: 解像度を縦横それぞれ半分に縮小する
- **プレビュー機能**: 加工後のイメージを画面上で確認（「プレビュー」「戻る」「次へ」）
- **逆順処理**: ファイル名を逆順に並べ替えて処理するオプション

## 動作環境・セットアップ

Python 3 と [Pillow](https://python-pillow.org/) が必要です（`tkinter` は Python 標準ライブラリを使用します）。

```bash
pip install -r requirements.txt
```

## 使い方

1. アプリを起動します。

   ```bash
   python app.py
   ```

2. **「参照」** ボタンから画像が入ったフォルダを選択します。
3. プルダウンから実行する処理（`trim` / `rotate` / `crop_half` / `crop_half_left` / `resize_half`）を選びます。
   - 必要に応じて **「ファイル名を逆順にする」** にチェックを入れます。
   - **「プレビュー」** ボタンで加工結果を確認できます。
4. **「Start」** ボタンをクリックすると処理が始まり、選択したフォルダ配下の `tmp/` フォルダに加工後の画像が保存されます。

## ファイル構成

```text
comic_editor/
├── app.py            # Tkinter GUI エントリーポイント
├── requirements.txt  # 依存パッケージ定義
├── README.md
└── lib/
    ├── editor.py     # 画像加工・保存処理 (ImgEditor)
    ├── getter.py     # 画像ファイル探索処理 (ImgGetter)
    └── viewer.py     # プレビュー画像生成処理 (ImgViewer)
```
