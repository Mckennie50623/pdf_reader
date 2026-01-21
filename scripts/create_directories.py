"""必要なディレクトリを作成するスクリプト"""
import sys
from pathlib import Path

# プロジェクトルートをパスに追加
sys.path.insert(0, str(Path(__file__).parent.parent))

from shared.config import get_config


def create_directories():
    """必要なディレクトリを作成"""
    print("=" * 50)
    print("ディレクトリ作成")
    print("=" * 50)
    
    try:
        config = get_config()
        
        # 出力ディレクトリ
        directories = [
            config.get_output_dir('screenshots'),
            config.get_output_dir('pdfs'),
            config.get_output_dir('ocr_results'),
        ]
        
        # ログディレクトリ
        log_file = config.get('logging.file')
        if log_file:
            directories.append(Path(log_file).parent)
        
        # 認証情報ディレクトリ
        creds_path = config.get('ocr.vision_api.credentials_path')
        if creds_path:
            directories.append(Path(creds_path).parent)
        
        # ディレクトリを作成
        print("\n作成するディレクトリ:")
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
            print(f"  ✓ {directory}")
        
        print("\n" + "=" * 50)
        print("ディレクトリ作成完了")
        print("=" * 50)
        
        return True
    
    except Exception as e:
        print(f"\nエラー: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = create_directories()
    sys.exit(0 if success else 1)
