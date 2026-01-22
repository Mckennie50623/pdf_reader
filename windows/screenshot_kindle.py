"""Kindleアプリからスクリーンショットを取得"""
import sys
import time
from pathlib import Path
from datetime import datetime
import pyautogui
import pygetwindow as gw
import keyboard

# プロジェクトルートをパスに追加
sys.path.insert(0, str(Path(__file__).parent.parent))

from shared.config import get_config
from shared.pdf_utils import images_to_pdf


class KindleScreenshotCapture:
    """Kindleスクリーンショットキャプチャクラス"""
    
    def __init__(self):
        """初期化"""
        self.config = get_config()
        self.window_title = self.config.get('screenshot.kindle.window_title', 'Kindle')
        self.interval = self.config.get('screenshot.kindle.screenshot_interval', 2)
        self.auto_page_turn = self.config.get('screenshot.kindle.auto_page_turn', True)
        self.page_turn_key = self.config.get('screenshot.kindle.page_turn_key', 'right')
        
        self.output_dir = self.config.get_output_dir('screenshots')
        self.session_dir = None
        self.screenshot_count = 0
        self.is_capturing = False
    
    def find_kindle_window(self):
        """Kindleウィンドウを検索"""
        windows = gw.getWindowsWithTitle(self.window_title)
        if not windows:
            print(f"エラー: '{self.window_title}' ウィンドウが見つかりません")
            print("利用可能なウィンドウ:")
            for window in gw.getAllWindows():
                if window.title:
                    print(f"  - {window.title}")
            return None
        return windows[0]
    
    def activate_window(self, window):
        """ウィンドウをアクティブ化"""
        if window.isMinimized:
            window.restore()
        window.activate()
        time.sleep(0.5)  # ウィンドウ切り替え待機
    
    def capture_screenshot(self):
        """スクリーンショットをキャプチャ"""
        window = self.find_kindle_window()
        if not window:
            return False
        
        self.activate_window(window)
        
        # ウィンドウ領域のスクリーンショットを取得
        screenshot = pyautogui.screenshot(region=(
            window.left,
            window.top,
            window.width,
            window.height
        ))
        
        # ファイル名を生成
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"kindle_{self.screenshot_count:04d}_{timestamp}.png"
        filepath = self.session_dir / filename
        
        # 保存
        screenshot.save(filepath)
        self.screenshot_count += 1
        print(f"スクリーンショット保存: {filename}")
        
        return True
    
    def turn_page(self):
        """ページをめくる"""
        if self.auto_page_turn:
            keyboard.press_and_release(self.page_turn_key)
            time.sleep(0.3)  # ページめくりアニメーション待機
    
    def start_capture(self, num_pages: int = None):
        """
        キャプチャを開始
        
        Args:
            num_pages: キャプチャするページ数（Noneの場合は手動停止まで継続）
        """
        # セッションディレクトリを作成
        session_name = datetime.now().strftime("kindle_%Y%m%d_%H%M%S")
        self.session_dir = self.output_dir / session_name
        self.session_dir.mkdir(parents=True, exist_ok=True)
        
        print("=" * 50)
        print("Kindleスクリーンショットキャプチャ")
        print("=" * 50)
        print(f"ウィンドウタイトル: {self.window_title}")
        print(f"キャプチャ間隔: {self.interval}秒")
        print(f"自動ページめくり: {'有効' if self.auto_page_turn else '無効'}")
        print(f"保存先: {self.session_dir}")
        print()
        print("Ctrl+Cで停止")
        print("=" * 50)
        print()
        
        self.is_capturing = True
        self.screenshot_count = 0
        
        try:
            if num_pages:
                # 指定ページ数をキャプチャ
                for i in range(num_pages):
                    if not self.is_capturing:
                        break
                    
                    print(f"ページ {i + 1}/{num_pages} をキャプチャ中...")
                    if not self.capture_screenshot():
                        break
                    
                    if i < num_pages - 1:  # 最後のページ以外
                        self.turn_page()
                        time.sleep(self.interval)
            else:
                # 手動停止まで継続
                while self.is_capturing:
                    if not self.capture_screenshot():
                        break
                    
                    self.turn_page()
                    time.sleep(self.interval)
        
        except KeyboardInterrupt:
            print("\n\nキャプチャを停止しました")
        
        finally:
            self.is_capturing = False
            print()
            print("=" * 50)
            print(f"キャプチャ完了: {self.screenshot_count} ページ")
            print(f"保存先: {self.session_dir}")
            print("=" * 50)
            
            return str(self.session_dir)


def main():
    """メイン処理"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Kindleからスクリーンショットを取得')
    parser.add_argument('-n', '--num-pages', type=int, help='キャプチャするページ数')
    parser.add_argument('--no-pdf', action='store_false', dest='create_pdf', help='PDFを作成しない（デフォルト: 作成する）')
    parser.add_argument('-o', '--output-pdf', help='出力PDFファイル名')
    
    args = parser.parse_args()
    
    # キャプチャ実行
    capturer = KindleScreenshotCapture()
    screenshot_dir = capturer.start_capture(num_pages=args.num_pages)
    
    # PDF作成
    if args.create_pdf and screenshot_dir:
        config = get_config()
        pdf_dir = config.get_output_dir('pdfs')
        
        if args.output_pdf:
            output_pdf = pdf_dir / args.output_pdf
        else:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_pdf = pdf_dir / f"kindle_{timestamp}.pdf"
        
        print(f"\nPDFを作成中...")
        quality = config.get('pdf.quality', 85)
        images_to_pdf(screenshot_dir, str(output_pdf), pattern="*.png", quality=quality)


if __name__ == "__main__":
    main()
