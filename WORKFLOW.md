# ワークフロー例

このドキュメントでは、典型的な使用例とワークフローを紹介します。

## ワークフロー1: Kindleの本をOCR処理

### ステップ1: スクリーンショット取得（Windows）

```powershell
# Kindleアプリを開き、目的のページを表示

# 仮想環境をアクティベート
.\venv\Scripts\Activate.ps1

# 100ページをキャプチャしてPDF作成
python windows\screenshot_kindle.py -n 100 -p -o kindle_book.pdf
```

**操作方法**:
1. Kindleアプリを開く
2. 開始ページを表示
3. 上記コマンドを実行
4. 自動的にスクリーンショットとページめくりが実行される
5. Ctrl+Cで停止可能

### ステップ2: OCR処理（WSL）

```bash
# WSLを起動
wsl

# プロジェクトディレクトリに移動
cd /mnt/c/Users/YOUR_USERNAME/source/pdf_reader

# 仮想環境をアクティベート
source venv_linux/bin/activate

# Tesseractで処理（無料）
python linux/ocr_processor.py output/pdfs/kindle_book.pdf -m tesseract

# または、Google Vision APIで処理（縦書き対応）
python linux/ocr_processor.py output/pdfs/kindle_book.pdf -m vision_api

# 検索可能なPDFを作成
python linux/ocr_processor.py output/pdfs/kindle_book.pdf -m tesseract -s output/pdfs/kindle_book_searchable.pdf
```

### ステップ3: 結果の確認

```bash
# OCR結果のテキストファイルを確認
cat output/ocr_results/kindle_book_tesseract.txt

# または
cat output/ocr_results/kindle_book_vision_api.txt
```

## ワークフロー2: ブラウザのWebページをOCR処理

### ステップ1: スクリーンショット取得（Windows）

```powershell
# ブラウザで目的のページを表示

# 仮想環境をアクティベート
.\venv\Scripts\Activate.ps1

# 20スクリーンショットをキャプチャしてPDF作成
python windows\screenshot_browser.py -n 20 -p -o webpage.pdf
```

### ステップ2: OCR処理（WSL）

```bash
# WSLで処理
wsl
cd /mnt/c/Users/YOUR_USERNAME/source/pdf_reader
source venv_linux/bin/activate

# OCR実行
python linux/ocr_processor.py output/pdfs/webpage.pdf -m tesseract
```

## ワークフロー3: 既存のPDFをOCR処理

既にPDFファイルがある場合は、直接OCR処理できます。

### WSL環境で実行

```bash
wsl
cd /mnt/c/Users/YOUR_USERNAME/source/pdf_reader
source venv_linux/bin/activate

# 既存PDFをOCR処理
python linux/ocr_processor.py /path/to/existing.pdf -m vision_api

# 検索可能なPDFを作成
python linux/ocr_processor.py /path/to/existing.pdf -m ocrmypdf -s output/pdfs/existing_searchable.pdf
```

## ワークフロー4: バッチ処理

複数のファイルを一括処理する例。

### スクリプト例（WSL）

```bash
#!/bin/bash
# batch_ocr.sh

cd /mnt/c/Users/YOUR_USERNAME/source/pdf_reader
source venv_linux/bin/activate

# output/pdfs/ 内のすべてのPDFを処理
for pdf in output/pdfs/*.pdf; do
    echo "処理中: $pdf"
    python linux/ocr_processor.py "$pdf" -m tesseract
done

echo "バッチ処理完了"
```

実行:
```bash
chmod +x batch_ocr.sh
./batch_ocr.sh
```

## カスタマイズ例

### カスタム設定で実行

`config.yaml` を編集してデフォルト設定を変更:

```yaml
screenshot:
  kindle:
    screenshot_interval: 3  # 間隔を3秒に変更
    page_turn_key: "space"  # スペースキーでページめくり

ocr:
  default_method: "vision_api"  # デフォルトをVision APIに変更
```

### 画像からPDFを作成

Pythonスクリプトを使用:

```python
from shared.pdf_utils import images_to_pdf

# スクリーンショットディレクトリからPDF作成
images_to_pdf(
    "output/screenshots/kindle_20240120_120000",
    "output/pdfs/my_book.pdf",
    pattern="*.png",
    quality=90
)
```

または、コマンドラインから:

```python
python -c "from shared.pdf_utils import images_to_pdf; images_to_pdf('output/screenshots/SESSION_DIR', 'output/pdfs/output.pdf')"
```

## OCRエンジンの比較

| エンジン | 速度 | 精度 | 縦書き | コスト |
|---------|------|------|--------|--------|
| Tesseract | ⭐⭐⭐ | ⭐⭐ | △ | 無料 |
| OCRmyPDF | ⭐⭐ | ⭐⭐⭐ | △ | 無料 |
| Vision API | ⭐ | ⭐⭐⭐⭐⭐ | ⭕ | 有料 |

### 推奨用途

- **Tesseract**: 横書きの一般的な文書、大量処理
- **OCRmyPDF**: 検索可能なPDFを作成したい場合
- **Vision API**: 縦書き文書、高精度が必要な場合

## トラブルシューティング

### キャプチャが正しく動作しない

1. ウィンドウタイトルを確認:
```python
import pygetwindow as gw
print([w.title for w in gw.getAllWindows() if w.title])
```

2. `config.yaml` の `window_title` を調整

### OCR精度が低い

1. スクリーンショットのDPIを上げる（`config.yaml`）
2. 画像の前処理を追加
3. Vision APIの使用を検討

### WSLからWindowsファイルにアクセスできない

- パスを確認: `/mnt/c/Users/...`
- パーミッションを確認: `ls -la`
- WSL設定を確認（SETUP.md参照）

## 高度な使用例

### Python APIとして使用

```python
from shared.config import get_config
from linux.ocr_tesseract import TesseractOCR
from shared.pdf_utils import PDFGenerator

# 設定読み込み
config = get_config()

# PDF生成
generator = PDFGenerator("output/pdfs/my_document.pdf", quality=90)
generator.create_pdf_from_images([
    "image1.png",
    "image2.png",
    "image3.png"
])

# OCR実行
ocr = TesseractOCR()
text = ocr.ocr_pdf("output/pdfs/my_document.pdf")
print(text)
```

### カスタムスクリプトの作成

プロジェクトのモジュールを使用して、独自のワークフローを構築できます。

```python
# custom_workflow.py
from windows.screenshot_kindle import KindleScreenshotCapture
from linux.ocr_vision_api import VisionAPIOCR
from shared.pdf_utils import images_to_pdf

def process_kindle_book(num_pages):
    # スクリーンショット取得
    capturer = KindleScreenshotCapture()
    screenshot_dir = capturer.start_capture(num_pages=num_pages)
    
    # PDF作成
    pdf_path = "output/pdfs/book.pdf"
    images_to_pdf(screenshot_dir, pdf_path)
    
    # OCR実行
    ocr = VisionAPIOCR()
    text = ocr.ocr_pdf(pdf_path)
    
    return text

# 実行
text = process_kindle_book(50)
print(text)
```
