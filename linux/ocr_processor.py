"""OCR処理のメインスクリプト"""
import sys
from pathlib import Path
import argparse

# プロジェクトルートをパスに追加
sys.path.insert(0, str(Path(__file__).parent.parent))

from shared.config import get_config
from linux.ocr_tesseract import TesseractOCR
from linux.ocr_vision_api import VisionAPIOCR, VisionAPIError


def main():
    """メイン処理"""
    parser = argparse.ArgumentParser(description='OCR処理を実行')
    parser.add_argument('input', help='入力ファイル（画像またはPDF）')
    parser.add_argument('-m', '--method', 
                        choices=['tesseract', 'ocrmypdf', 'vision_api', 'auto'],
                        help='OCRメソッド（autoの場合は設定ファイルから取得）')
    parser.add_argument('-o', '--output', help='出力ファイル（PDFの場合は検索可能なPDF、画像の場合はテキストファイル）')
    parser.add_argument('-t', '--text', action='store_true', help='テキストファイルを出力（PDFの場合でも）')
    
    args = parser.parse_args()
    
    # 設定読み込み
    config = get_config()
    
    # OCRメソッドを決定
    method = args.method
    if not method or method == 'auto':
        method = config.get('ocr.default_method', 'tesseract')
    
    print("=" * 50)
    print("OCR処理")
    print("=" * 50)
    print(f"入力ファイル: {args.input}")
    print(f"OCRメソッド: {method}")
    print("=" * 50)
    print()
    
    # 入力ファイルチェック
    input_path = Path(args.input)
    if not input_path.exists():
        print(f"エラー: ファイルが見つかりません: {input_path}")
        sys.exit(1)
    
    # 出力パスを決定
    is_pdf = input_path.suffix.lower() == '.pdf'
    if args.output:
        output_path = args.output
    else:
        if is_pdf and not args.text:
            # PDFの場合は検索可能なPDFをデフォルトで作成
            pdf_dir = config.get_output_dir('pdfs')
            output_path = pdf_dir / f"{input_path.stem}_{method}_ocr.pdf"
        else:
            # テキストファイルを出力
            output_dir = config.get_output_dir('ocr_results')
            output_path = output_dir / f"{input_path.stem}_{method}.txt"
    
    try:
        # OCR処理を実行
        if method in ['tesseract', 'ocrmypdf']:
            ocr = TesseractOCR()
            
            if is_pdf and not args.text:
                # 検索可能なPDF作成（デフォルト）
                ocr.ocr_pdf_searchable(str(input_path), str(output_path))
                print(f"\n検索可能なPDFを作成しました: {output_path}")
            else:
                # テキスト抽出
                if is_pdf:
                    text = ocr.ocr_pdf(str(input_path), str(output_path))
                else:
                    text = ocr.ocr_image(str(input_path))
                    with open(output_path, 'w', encoding='utf-8') as f:
                        f.write(text)
                
                print(f"\nOCR結果を保存しました: {output_path}")
                print(f"\n抽出されたテキスト（最初の500文字）:\n{text[:500]}...")
        
        elif method == 'vision_api':
            try:
                ocr = VisionAPIOCR()
                
                if is_pdf and not args.text:
                    # 検索可能なPDF作成（デフォルト）
                    ocr.ocr_pdf_searchable(str(input_path), str(output_path))
                    print(f"\n検索可能なPDFを作成しました: {output_path}")
                else:
                    # テキスト抽出
                    if is_pdf:
                        text = ocr.ocr_pdf(str(input_path), str(output_path))
                    else:
                        result = ocr.ocr_image(str(input_path))
                        text = result['text']
                        with open(output_path, 'w', encoding='utf-8') as f:
                            f.write(text)
                    
                    print(f"\nOCR結果を保存しました: {output_path}")
                    print(f"\n抽出されたテキスト（最初の500文字）:\n{text[:500]}...")
            
            except VisionAPIError as e:
                print(f"エラー: {e}")
                sys.exit(1)
        
        else:
            print(f"エラー: 不明なOCRメソッド: {method}")
            sys.exit(1)
        
        print("\n処理完了！")
    
    except Exception as e:
        print(f"\nエラーが発生しました: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
