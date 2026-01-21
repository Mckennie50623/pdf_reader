# クイックスタートガイド

5分で始める PDF Reader with OCR

## 前提条件

- ✅ Windows 10/11
- ✅ Python 3.8以上
- ✅ WSL2（Ubuntu）

## セットアップ（5分）

### 1. リポジトリをクローン（Windows）

```powershell
cd C:\Users\YOUR_USERNAME\source
git clone <repository-url> pdf_reader
cd pdf_reader
```

### 2. Windows環境をセットアップ

```powershell
# 仮想環境作成
python -m venv venv
.\venv\Scripts\Activate.ps1

# パッケージインストール
pip install -r requirements.txt
pip install -r windows\requirements.txt

# 環境チェック
python scripts\check_environment.py
```

### 3. WSL環境をセットアップ

```bash
# WSL起動
wsl

# プロジェクトに移動
cd /mnt/c/Users/YOUR_USERNAME/source/pdf_reader

# システムパッケージインストール
sudo apt-get update
sudo apt-get install -y tesseract-ocr tesseract-ocr-jpn ocrmypdf poppler-utils python3-pip python3-venv

# Python環境セットアップ
python3 -m venv venv_linux
source venv_linux/bin/activate
pip install -r requirements.txt
pip install -r linux/requirements.txt

# 環境チェック
python scripts/check_environment.py
```

## 使い方（3ステップ）

### ステップ1: スクリーンショット（Windows）

Kindleの本をキャプチャ:

```powershell
# Kindleアプリを開いて、本の最初のページを表示
python windows\screenshot_kindle.py -n 50 -p -o my_book.pdf
```

ブラウザの記事をキャプチャ:

```powershell
# ブラウザでページを開く
python windows\screenshot_browser.py -n 10 -p -o webpage.pdf
```

### ステップ2: OCR処理（WSL）

```bash
wsl
cd /mnt/c/Users/YOUR_USERNAME/source/pdf_reader
source venv_linux/bin/activate

# 無料のTesseractでOCR
python linux/ocr_processor.py output/pdfs/my_book.pdf

# 結果を確認
cat output/ocr_results/my_book_tesseract.txt
```

### ステップ3: 完成！

OCR結果が `output/ocr_results/` に保存されます。

## よくある使用例

### 📚 Kindle本を検索可能なPDFに

```powershell
# Windows: スクリーンショット
python windows\screenshot_kindle.py -n 100 -p -o kindle_book.pdf
```

```bash
# WSL: 検索可能なPDFを作成
python linux/ocr_processor.py output/pdfs/kindle_book.pdf -s output/pdfs/kindle_book_searchable.pdf
```

### 🌐 Webページをテキスト抽出

```powershell
# Windows: スクリーンショット
python windows\screenshot_browser.py -n 20 -p -o article.pdf
```

```bash
# WSL: テキスト抽出
python linux/ocr_processor.py output/pdfs/article.pdf
```

### 📖 縦書き本の処理（Google Vision API）

```bash
# 認証情報を設定（初回のみ）
export GOOGLE_APPLICATION_CREDENTIALS="/mnt/c/Users/YOUR_USERNAME/source/pdf_reader/credentials/google-vision-api.json"

# Vision APIでOCR（高精度・縦書き対応）
python linux/ocr_processor.py output/pdfs/vertical_book.pdf -m vision_api
```

## カスタマイズ

`config.yaml` を編集して設定をカスタマイズ:

```yaml
screenshot:
  kindle:
    screenshot_interval: 2  # キャプチャ間隔（秒）
    auto_page_turn: true    # 自動ページめくり

ocr:
  default_method: "tesseract"  # OCRエンジン選択
  language: "jpn"              # 言語
```

## トラブルシューティング

### ❌ Kindleウィンドウが見つからない

```powershell
# 利用可能なウィンドウを確認
python -c "import pygetwindow as gw; [print(w.title) for w in gw.getAllWindows() if w.title]"

# config.yamlのwindow_titleを調整
```

### ❌ WSLでファイルにアクセスできない

WindowsのパスをWSLパスに変換:
- Windows: `C:\Users\username\source\pdf_reader`
- WSL: `/mnt/c/Users/username/source/pdf_reader`

### ❌ OCR精度が低い

1. PDF品質を上げる（config.yamlで`quality: 95`に設定）
2. Google Vision APIを使用（`-m vision_api`）

## 次のステップ

- 📖 [詳細なセットアップ](SETUP.md)
- 🔄 [ワークフロー例](WORKFLOW.md)
- 📚 [完全なドキュメント](README.md)

## ヘルプ

```powershell
# Windows
python windows\screenshot_kindle.py --help
python windows\screenshot_browser.py --help
```

```bash
# WSL
python linux/ocr_processor.py --help
python linux/ocr_tesseract.py --help
python linux/ocr_vision_api.py --help
```

Happy OCRing! 📄✨
