"""PDFからテキストを抽出して検証するスクリプト"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from pypdf import PdfReader

def test_pdf_text(pdf_path: str):
    """PDFからテキストを抽出して表示"""
    reader = PdfReader(pdf_path)
    
    print(f"PDFファイル: {pdf_path}")
    print(f"ページ数: {len(reader.pages)}")
    print("=" * 50)
    
    total_text = ""
    for i, page in enumerate(reader.pages, 1):
        text = page.extract_text()
        print(f"\nページ {i}:")
        print(f"テキスト長: {len(text)} 文字")
        if text.strip():
            print(f"最初の200文字: {text[:200]}...")
            total_text += text
        else:
            print("テキストが見つかりませんでした")
    
    print("\n" + "=" * 50)
    print(f"合計テキスト長: {len(total_text)} 文字")
    if total_text.strip():
        print("✓ PDFにテキストが埋め込まれています")
    else:
        print("✗ PDFにテキストが埋め込まれていません")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("使用方法: python scripts/test_pdf_text.py <PDFファイルパス>")
        sys.exit(1)
    
    test_pdf_text(sys.argv[1])
