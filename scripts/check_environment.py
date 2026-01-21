"""環境チェックスクリプト"""
import sys
import platform
import subprocess
from pathlib import Path


def check_python_version():
    """Pythonバージョンをチェック"""
    version = sys.version_info
    print(f"Python: {version.major}.{version.minor}.{version.micro}")
    
    if version.major >= 3 and version.minor >= 8:
        print("  ✓ Pythonバージョン要件を満たしています")
        return True
    else:
        print("  ✗ Python 3.8以上が必要です")
        return False


def check_module(module_name):
    """Pythonモジュールがインストールされているかチェック"""
    try:
        __import__(module_name)
        print(f"  ✓ {module_name}")
        return True
    except ImportError:
        print(f"  ✗ {module_name} がインストールされていません")
        return False


def check_command(command, args=["--version"]):
    """コマンドが利用可能かチェック"""
    try:
        result = subprocess.run(
            [command] + args,
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            version = result.stdout.strip().split('\n')[0]
            print(f"  ✓ {command}: {version}")
            return True
        else:
            print(f"  ✗ {command} が見つかりません")
            return False
    except (subprocess.TimeoutExpired, FileNotFoundError):
        print(f"  ✗ {command} が見つかりません")
        return False


def main():
    """メイン処理"""
    print("=" * 60)
    print("環境チェック")
    print("=" * 60)
    
    # プラットフォーム情報
    print(f"\nプラットフォーム: {platform.system()} {platform.release()}")
    print(f"マシン: {platform.machine()}")
    
    # Pythonバージョンチェック
    print("\n【Pythonバージョン】")
    python_ok = check_python_version()
    
    # 共通モジュールチェック
    print("\n【共通Pythonモジュール】")
    common_modules = [
        'yaml',
        'PIL',
        'reportlab',
        'pypdf',
    ]
    common_ok = all(check_module(m) for m in common_modules)
    
    # Windows固有チェック
    if platform.system() == "Windows":
        print("\n【Windows固有モジュール】")
        windows_modules = [
            'pyautogui',
            'pygetwindow',
            'keyboard',
        ]
        windows_ok = all(check_module(m) for m in windows_modules)
    else:
        windows_ok = True
    
    # Linux固有チェック
    if platform.system() == "Linux":
        print("\n【Linux固有モジュール】")
        linux_modules = [
            'pytesseract',
            'pdf2image',
        ]
        linux_modules_ok = all(check_module(m) for m in linux_modules)
        
        print("\n【システムコマンド】")
        commands_ok = all([
            check_command('tesseract', ['--version']),
            check_command('ocrmypdf', ['--version']),
            check_command('pdftoppm', ['-v']),
        ])
        
        linux_ok = linux_modules_ok and commands_ok
    else:
        linux_ok = True
    
    # Google Cloud Vision API（オプション）
    print("\n【Google Cloud Vision API（オプション）】")
    vision_ok = check_module('google.cloud.vision')
    
    # 環境変数チェック
    print("\n【環境変数】")
    google_creds = os.environ.get('GOOGLE_APPLICATION_CREDENTIALS')
    if google_creds:
        print(f"  GOOGLE_APPLICATION_CREDENTIALS: {google_creds}")
        if Path(google_creds).exists():
            print("    ✓ 認証ファイルが存在します")
        else:
            print("    ✗ 認証ファイルが見つかりません")
    else:
        print("  GOOGLE_APPLICATION_CREDENTIALS: 未設定")
        print("    ℹ Vision APIを使用する場合は設定が必要です")
    
    # 結果サマリー
    print("\n" + "=" * 60)
    print("チェック結果")
    print("=" * 60)
    
    all_ok = python_ok and common_ok and windows_ok and linux_ok
    
    if all_ok:
        print("✓ すべての必須要件を満たしています")
        
        if not vision_ok:
            print("\nℹ オプション:")
            print("  - Google Cloud Vision APIモジュールがインストールされていません")
            print("    縦書きOCRを使用する場合はインストールしてください:")
            print("    pip install google-cloud-vision")
    else:
        print("✗ いくつかの要件が満たされていません")
        print("\n不足しているモジュールをインストールしてください:")
        
        if platform.system() == "Windows":
            print("  pip install -r requirements.txt")
            print("  pip install -r windows\\requirements.txt")
        else:
            print("  pip install -r requirements.txt")
            print("  pip install -r linux/requirements.txt")
    
    print("=" * 60)
    
    return 0 if all_ok else 1


if __name__ == "__main__":
    import os
    sys.exit(main())
