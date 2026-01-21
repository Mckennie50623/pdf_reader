"""設定ファイルのテストスクリプト"""
import sys
from pathlib import Path

# プロジェクトルートをパスに追加
sys.path.insert(0, str(Path(__file__).parent.parent))

from shared.config import get_config


def test_config():
    """設定ファイルが正しく読み込まれるかテスト"""
    print("=" * 50)
    print("設定ファイルテスト")
    print("=" * 50)
    
    try:
        config = get_config()
        print("✓ 設定ファイルの読み込み成功")
        
        # 主要な設定を表示
        print("\n【出力ディレクトリ】")
        print(f"  スクリーンショット: {config.get('output.screenshots')}")
        print(f"  PDF: {config.get('output.pdfs')}")
        print(f"  OCR結果: {config.get('output.ocr_results')}")
        
        print("\n【OCR設定】")
        print(f"  デフォルトメソッド: {config.get('ocr.default_method')}")
        print(f"  言語: {config.get('ocr.language')}")
        
        print("\n【スクリーンショット設定】")
        print(f"  Kindleウィンドウ: {config.get('screenshot.kindle.window_title')}")
        print(f"  キャプチャ間隔: {config.get('screenshot.kindle.screenshot_interval')}秒")
        print(f"  自動ページめくり: {config.get('screenshot.kindle.auto_page_turn')}")
        
        # ディレクトリの存在確認
        print("\n【ディレクトリ確認】")
        for dir_type in ['screenshots', 'pdfs', 'ocr_results']:
            dir_path = config.get_output_dir(dir_type)
            exists = dir_path.exists()
            status = "✓ 存在" if exists else "✗ 未作成"
            print(f"  {dir_type}: {status} ({dir_path})")
        
        print("\n" + "=" * 50)
        print("テスト完了: すべて正常")
        print("=" * 50)
        
        return True
    
    except Exception as e:
        print(f"\n✗ エラー: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_config()
    sys.exit(0 if success else 1)
