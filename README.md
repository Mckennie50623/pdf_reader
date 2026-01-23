# PDF Reader with OCR

Kindleやブラウザからスクリーンショットを取得し、PDFに変換してOCR処理を行うプロジェクトです。

## 機能

- **スクリーンショット取得** (Windows)
  - Kindleアプリからの自動スクリーンショット
  - ブラウザからの自動スクリーンショット
  
- **PDF変換** (Windows/WSL)
  - 複数の画像を1つのPDFに結合

- **OCR処理** (WSL)
  - OCRmyPDF / Tesseract (無料オプション)
  - Google Cloud Vision API (縦書き対応)

## プロジェクト構造

```
pdf_reader/
├── windows/              # Windows環境で実行するスクリプト
│   ├── screenshot_kindle.py   # Kindleスクリーンショット
│   ├── screenshot_browser.py  # ブラウザスクリーンショット
│   └── requirements.txt       # Windows用依存関係
├── linux/                # WSL/Linux環境で実行するスクリプト
│   ├── ocr_processor.py       # OCR処理メイン
│   ├── ocr_tesseract.py       # Tesseract処理
│   ├── ocr_vision_api.py      # Google Vision API処理
│   └── requirements.txt       # Linux用依存関係
├── shared/               # 共通ユーティリティ
│   ├── __init__.py
│   ├── pdf_utils.py           # PDF操作関連
│   └── config.py              # 設定管理
├── output/               # 出力ファイル
│   ├── screenshots/           # スクリーンショット保存先
│   ├── pdfs/                  # 生成PDF保存先
│   └── ocr_results/           # OCR結果保存先
├── config.yaml           # 設定ファイル
├── requirements.txt      # 共通依存関係
└── README.md
```

## セットアップ

### Windows環境

```powershell
# Python仮想環境の作成
python -m venv venv
.\venv\Scripts\Activate.ps1

# 依存関係のインストール
pip install -r requirements.txt
pip install -r windows\requirements.txt
```

### WSL環境

```bash
# リポジトリへ移動（Windowsのパスを指定）
cd /mnt/c/Users/YOUR_USERNAME/source/pdf_reader

# Python仮想環境の作成
python3 -m venv venv_linux
source venv_linux/bin/activate

# 依存関係のインストール
pip install -r requirements.txt
pip install -r linux/requirements.txt

# Tesseractのインストール（Ubuntu/Debian）
sudo apt-get update
sudo apt-get install -y tesseract-ocr tesseract-ocr-jpn
sudo apt-get install -y ocrmypdf
```

## 使用方法

### 1. スクリーンショット取得（Windows）

```powershell
# Kindleからスクリーンショット（範囲選択あり）
python windows\screenshot_kindle.py

# Kindleからスクリーンショット（範囲選択なし、ウィンドウ全体）
python windows\screenshot_kindle.py --no-region-select

# ブラウザからスクリーンショット（範囲選択あり）
python windows\screenshot_browser.py

# ブラウザからスクリーンショット（範囲選択なし、ウィンドウ全体）
python windows\screenshot_browser.py --no-region-select
```

**範囲選択機能:**
- デフォルトで範囲選択画面が表示されます
- マウスでドラッグして、キャプチャしたい範囲を選択できます
- ESCキーでキャンセルすると、ウィンドウ全体をキャプチャします
- `--no-region-select`オプションで範囲選択をスキップできます

**PDF作成について:**
- 選択した範囲のサイズに合わせてPDFページサイズが自動調整されます
- 余白なしで画像がPDFに変換されます
- 各ページは画像のサイズにぴったり合わせて作成されます

### 2. OCR処理（WSL）

```bash
# Tesseractを使用
python linux/ocr_processor.py output/pdfs/book.pdf --method tesseract

# Google Vision APIを使用
python linux/ocr_processor.py output/pdfs/book.pdf --method vision_api
```

## 設定

`config.yaml` で各種設定を管理します：

- スクリーンショットの保存先
- PDF設定
  - `pdf.quality`: JPEG品質（1-100）
  - `pdf.fit_to_page`: `false`（デフォルト）で画像サイズに合わせて余白なし、`true`でA4サイズに合わせる
- OCRエンジンの選択
- Google Cloud Vision APIの認証情報
- 出力フォーマット

## 注意事項

- Windows側で作成したファイルは、WSL側から `/mnt/c/...` パスでアクセスできます
- 改行コードの違いに注意してください（Git設定で `core.autocrlf=false` を推奨）
- WSL側でのパーミッション問題が発生した場合は、`wsl.conf` の設定を確認してください
