# セットアップガイド

このドキュメントでは、WindowsとWSL環境でのプロジェクトセットアップ手順を説明します。

## 前提条件

### Windows環境
- Windows 10/11
- Python 3.8以上
- WSL2（Ubuntu推奨）

### WSL環境
- Ubuntu 20.04以上
- Python 3.8以上

## セットアップ手順

### 1. リポジトリのクローン（Windows）

```powershell
cd C:\Users\YOUR_USERNAME\source
git clone <repository-url> pdf_reader
cd pdf_reader
```

### 2. Windows環境のセットアップ

#### Python仮想環境の作成

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

PowerShellの実行ポリシーでエラーが出る場合:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

#### 依存関係のインストール

```powershell
pip install --upgrade pip
pip install -r requirements.txt
pip install -r windows\requirements.txt
```

### 3. WSL環境のセットアップ

#### WSLを起動してリポジトリに移動

```bash
# WSLを起動
wsl

# Windowsのリポジトリにアクセス
cd /mnt/c/Users/YOUR_USERNAME/source/pdf_reader
```

**注意**: `YOUR_USERNAME` は実際のWindowsユーザー名に置き換えてください。

#### システムパッケージのインストール

```bash
# システムパッケージの更新
sudo apt-get update
sudo apt-get upgrade -y

# Tesseractとその他のツールをインストール
sudo apt-get install -y \
    tesseract-ocr \
    tesseract-ocr-jpn \
    tesseract-ocr-jpn-vert \
    ocrmypdf \
    poppler-utils \
    python3-pip \
    python3-venv
```

#### Python仮想環境の作成（WSL用）

```bash
python3 -m venv venv_linux
source venv_linux/bin/activate
```

#### 依存関係のインストール

```bash
pip install --upgrade pip
pip install -r requirements.txt
pip install -r linux/requirements.txt
```

### 4. 設定ファイルの準備

#### 設定ファイルの確認

`config.yaml` を確認し、必要に応じて設定を変更します。

#### 環境変数の設定（オプション）

Google Cloud Vision APIを使用する場合:

1. Google Cloud Consoleで認証情報を作成
2. JSONキーをダウンロード
3. `credentials/` ディレクトリを作成して配置

```powershell
# Windows
mkdir credentials
# credentials/google-vision-api.json にキーファイルを配置
```

```bash
# WSL
mkdir -p credentials
# credentials/google-vision-api.json にキーファイルを配置
```

4. `.env` ファイルを作成（オプション）

```bash
cp .env.example .env
# .env ファイルを編集
```

### 5. ディレクトリ構造の確認

初回実行時に自動的に作成されますが、手動で作成することもできます:

```powershell
# Windows
mkdir output\screenshots, output\pdfs, output\ocr_results, logs
```

```bash
# WSL
mkdir -p output/screenshots output/pdfs output/ocr_results logs
```

## WSL設定の最適化

### ファイルパーミッション問題の解決

WSLでWindowsファイルシステムのファイルを扱う際、パーミッション問題が発生する場合があります。

`/etc/wsl.conf` を編集:

```bash
sudo nano /etc/wsl.conf
```

以下を追加:

```ini
[automount]
options = "metadata,umask=22,fmask=11"

[interop]
appendWindowsPath = true
```

設定を反映（Windowsで実行）:
```powershell
wsl --shutdown
wsl
```

### Git改行コード設定

Windows/WSL間でファイルを共有する場合、改行コードの設定を推奨:

```bash
git config --global core.autocrlf false
```

## 動作確認

### Windows環境

```powershell
# 設定が正しく読み込まれるか確認
python -c "from shared.config import get_config; print(get_config().get('ocr.default_method'))"
```

### WSL環境

```bash
# Tesseractの確認
tesseract --version

# OCRmyPDFの確認
ocrmypdf --version

# Python設定の確認
python3 -c "from shared.config import get_config; print(get_config().get('ocr.default_method'))"
```

## トラブルシューティング

### Windows: pygetwindow のインストールエラー

```powershell
pip install pygetwindow --force-reinstall
```

### WSL: Tesseract言語データが見つからない

```bash
# 言語データの確認
tesseract --list-langs

# 日本語データの再インストール
sudo apt-get install --reinstall tesseract-ocr-jpn
```

### WSL: Google Cloud Vision API認証エラー

```bash
# 環境変数を確認
echo $GOOGLE_APPLICATION_CREDENTIALS

# 環境変数を設定
export GOOGLE_APPLICATION_CREDENTIALS="/mnt/c/Users/YOUR_USERNAME/source/pdf_reader/credentials/google-vision-api.json"
```

### WSL: パスの問題

Windows パス（`C:\Users\...`）は WSL では `/mnt/c/Users/...` としてアクセスします。
スクリプト内でパスを扱う際は、Pythonの `Path` クラスを使用することで自動的に変換されます。

## 次のステップ

セットアップが完了したら、[README.md](README.md) の使用方法セクションを参照してください。
