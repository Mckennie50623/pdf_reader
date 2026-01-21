# アーキテクチャ設計

このドキュメントでは、プロジェクトのアーキテクチャと設計判断について説明します。

## システム概要

```
┌─────────────────────────────────────────────────────────────┐
│                        Windows Environment                   │
│                                                              │
│  ┌──────────────┐        ┌──────────────┐                  │
│  │   Kindle     │        │   Browser    │                  │
│  │     App      │        │              │                  │
│  └──────┬───────┘        └──────┬───────┘                  │
│         │                       │                           │
│         ▼                       ▼                           │
│  ┌──────────────────────────────────────┐                  │
│  │   Screenshot Capture Scripts         │                  │
│  │  - screenshot_kindle.py              │                  │
│  │  - screenshot_browser.py             │                  │
│  └──────────────┬───────────────────────┘                  │
│                 │                                           │
│                 ▼                                           │
│         [Screenshots]                                       │
│                 │                                           │
│                 ▼                                           │
│         [PDF Generator]                                     │
│                 │                                           │
└─────────────────┼───────────────────────────────────────────┘
                  │
                  │ (Shared filesystem via /mnt/c/)
                  │
┌─────────────────▼───────────────────────────────────────────┐
│                         WSL Environment                      │
│                                                              │
│         [PDF Files]                                          │
│                 │                                           │
│                 ▼                                           │
│  ┌──────────────────────────────────────┐                  │
│  │      OCR Processing Engine           │                  │
│  │  ┌────────────────────────────────┐  │                  │
│  │  │  ocr_processor.py              │  │                  │
│  │  └───────────┬────────────────────┘  │                  │
│  │              │                        │                  │
│  │      ┌───────┴────────┬──────────────┤                  │
│  │      ▼                ▼              ▼                  │
│  │  ┌────────┐    ┌──────────┐  ┌────────────┐           │
│  │  │Tesseract│    │OCRmyPDF │  │Vision API  │           │
│  │  └────────┘    └──────────┘  └────────────┘           │
│  └──────────────────────────────────────────────           │
│                 │                                           │
│                 ▼                                           │
│         [OCR Results]                                       │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

## ディレクトリ構造

```
pdf_reader/
├── windows/              # Windows固有のコード
│   ├── screenshot_kindle.py
│   ├── screenshot_browser.py
│   └── requirements.txt
│
├── linux/                # Linux/WSL固有のコード
│   ├── ocr_processor.py
│   ├── ocr_tesseract.py
│   ├── ocr_vision_api.py
│   └── requirements.txt
│
├── shared/               # 共有コード
│   ├── __init__.py
│   ├── config.py         # 設定管理
│   └── pdf_utils.py      # PDF操作
│
├── scripts/              # ユーティリティスクリプト
│   ├── test_config.py
│   ├── check_environment.py
│   └── create_directories.py
│
├── output/               # 生成ファイル
│   ├── screenshots/
│   ├── pdfs/
│   └── ocr_results/
│
├── credentials/          # 認証情報（.gitignore）
│
├── logs/                 # ログファイル
│
├── config.yaml           # 設定ファイル
├── requirements.txt      # 共通依存関係
├── README.md
├── SETUP.md
├── WORKFLOW.md
├── QUICKSTART.md
└── ARCHITECTURE.md
```

## 設計判断

### 1. Windows/WSL分離アーキテクチャ

**判断**: スクリーンショット（Windows）とOCR処理（WSL）を分離

**理由**:
- Windows: GUIアプリケーション（Kindle、ブラウザ）へのアクセスが必要
- WSL: Linux専用のOCRツール（Tesseract、OCRmyPDF）を使用
- 各環境の強みを活かす

**メリット**:
- ✅ 各プラットフォームのネイティブツールを使用
- ✅ 依存関係の分離
- ✅ 環境ごとの最適化

**デメリット**:
- ⚠️ 環境間のファイル共有が必要
- ⚠️ セットアップが複雑

### 2. ファイルシステム共有

**実装**: WindowsファイルシステムをWSLからマウント（`/mnt/c/`）

**理由**:
- リポジトリの二重管理を避ける
- ファイルの自動同期
- シンプルなワークフロー

**注意点**:
- パーミッションの管理が必要
- パフォーマンスがWSLネイティブより劣る場合がある
- 改行コードの統一が必要（Git設定）

### 3. モジュール構造

```
shared/
├── config.py      # 中央集権的な設定管理
└── pdf_utils.py   # PDF操作の共通ロジック

windows/           # Windows固有の機能
└── screenshot_*.py

linux/             # Linux固有の機能
└── ocr_*.py
```

**判断**: 環境別と共通ロジックを分離

**理由**:
- コードの再利用性向上
- メンテナンス性向上
- 依存関係の明確化

### 4. 設定管理

**実装**: YAML形式の設定ファイル（`config.yaml`）

```yaml
output:
  screenshots: "output/screenshots"
  pdfs: "output/pdfs"

screenshot:
  kindle:
    window_title: "Kindle"
    
ocr:
  default_method: "tesseract"
```

**理由**:
- 人間が読みやすい
- コメント記述可能
- 階層構造をサポート

**代替案**: JSON、TOML
- JSON: コメント不可、可読性が劣る
- TOML: YAMLより知名度が低い

### 5. OCRエンジンの選択肢

```
Strategy Pattern の実装:

ocr_processor.py
    ├── TesseractOCR
    ├── OCRmyPDF (Tesseract wrapper)
    └── VisionAPIOCR
```

**判断**: 複数のOCRエンジンをサポート

**理由**:
- ユースケースによって最適なエンジンが異なる
- コスト vs 精度のトレードオフ
- 縦書き対応の有無

**比較**:

| エンジン      | 用途                      | コスト | 縦書き |
|--------------|---------------------------|--------|--------|
| Tesseract    | 基本的な横書きOCR          | 無料   | △      |
| OCRmyPDF     | 検索可能なPDF作成         | 無料   | △      |
| Vision API   | 高精度・縦書き対応         | 有料   | ⭕      |

## データフロー

### スクリーンショット → PDF → OCR フロー

```
1. Screenshot Capture
   ↓
   [PNG files] → output/screenshots/SESSION_DIR/
   ↓
2. PDF Generation
   ↓
   [PDF file] → output/pdfs/
   ↓
3. OCR Processing
   ↓
   [Text file] → output/ocr_results/
```

### ファイル命名規則

```
スクリーンショット:
  kindle_0001_20240120_120030.png
  browser_0042_20240120_120035.png

PDF:
  kindle_20240120_120000.pdf
  browser_20240120_120100.pdf

OCR結果:
  kindle_20240120_120000_tesseract.txt
  kindle_20240120_120000_vision_api.txt
```

## エラーハンドリング

### 階層的エラーハンドリング

1. **個別関数レベル**: try-exceptで個別エラーをキャッチ
2. **クラスレベル**: カスタム例外（`VisionAPIError`など）
3. **スクリプトレベル**: メインループでキャッチして適切なメッセージ表示

```python
try:
    # 処理
except SpecificError as e:
    # 具体的なエラー処理
except Exception as e:
    # 一般的なエラー処理
    traceback.print_exc()
    sys.exit(1)
```

## パフォーマンス考慮事項

### 1. 画像圧縮

**実装**: PDFGenerator での JPEG 圧縮

```python
img.save(img_buffer, format='JPEG', quality=85, optimize=True)
```

**理由**:
- PDFファイルサイズの削減
- メモリ使用量の削減
- 処理速度の向上

### 2. バッチ処理

**実装**: ページ単位での処理

```python
for i, image in enumerate(images):
    # ページごとに処理
    text = ocr.process(image)
```

**理由**:
- 進捗表示が可能
- メモリ使用量の制御
- エラー発生時の部分的なリカバリー

### 3. 一時ファイルの管理

**実装**: PDF to Image変換時の一時ファイル削除

```python
finally:
    if os.path.exists(temp_image_path):
        os.remove(temp_image_path)
```

**理由**:
- ディスク容量の節約
- セキュリティ（機密情報の削除）

## セキュリティ考慮事項

### 1. 認証情報の管理

```
credentials/
└── google-vision-api.json  # .gitignoreに追加
```

**実装**:
- 環境変数での管理
- `.gitignore`で除外
- `.env.example`でテンプレート提供

### 2. ファイルパーミッション

WSL設定（`/etc/wsl.conf`）でパーミッションを適切に設定:

```ini
[automount]
options = "metadata,umask=22,fmask=11"
```

## 拡張性

### 新しいスクリーンショットソースの追加

```python
# windows/screenshot_custom.py
class CustomScreenshotCapture:
    def __init__(self):
        self.config = get_config()
    
    def capture_screenshot(self):
        # 実装
        pass
```

### 新しいOCRエンジンの追加

```python
# linux/ocr_custom.py
class CustomOCR:
    def __init__(self):
        self.config = get_config()
    
    def ocr_pdf(self, pdf_path: str) -> str:
        # 実装
        pass
```

### Python APIとしての使用

```python
from shared.config import get_config
from linux.ocr_tesseract import TesseractOCR

config = get_config()
ocr = TesseractOCR()
text = ocr.ocr_pdf("my_document.pdf")
```

## テスト戦略

### 環境チェック

```bash
python scripts/check_environment.py
```

### 設定テスト

```bash
python scripts/test_config.py
```

### 統合テスト

手動テスト:
1. スクリーンショットキャプチャ
2. PDF生成
3. OCR処理
4. 結果確認

## 今後の改善点

1. **自動テストの追加**: pytest によるユニットテスト
2. **CI/CD**: GitHub Actions での自動テスト
3. **GUI版**: PyQt/Tkinter での GUI インターフェース
4. **クラウド対応**: AWS/GCP でのバッチ処理
5. **並列処理**: マルチプロセスでの高速化
6. **進捗表示**: tqdm での進捗バー表示

## まとめ

このアーキテクチャは以下の原則に基づいています:

1. **関心の分離**: 環境別・機能別にコードを分離
2. **設定の外部化**: YAML での柔軟な設定管理
3. **拡張性**: 新しいソース・エンジンの追加が容易
4. **保守性**: 明確なディレクトリ構造とモジュール分割
5. **実用性**: 実際のワークフローを考慮した設計
