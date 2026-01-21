"""Tesseractを使用したOCR処理"""
import sys
from pathlib import Path
import pytesseract
from pdf2image import convert_from_path
from PIL import Image

# プロジェクトルートをパスに追加
sys.path.insert(0, str(Path(__file__).parent.parent))

from shared.config import get_config


class TesseractOCR:
    """Tesseract OCRクラス"""
    
    def __init__(self):
        """初期化"""
        self.config = get_config()
        self.language = self.config.get('ocr.language', 'jpn')
        self.tesseract_config = self.config.get('ocr.tesseract.config', '--psm 1 --oem 3')
    
    def ocr_image(self, image_path: str) -> str:
        """
        画像からテキストを抽出
        
        Args:
            image_path: 画像ファイルパス
        
        Returns:
            抽出されたテキスト
        """
        img = Image.open(image_path)
        text = pytesseract.image_to_string(
            img,
            lang=self.language,
            config=self.tesseract_config
        )
        return text
    
    def ocr_pdf(self, pdf_path: str, output_path: str = None) -> str:
        """
        PDFからテキストを抽出
        
        Args:
            pdf_path: PDFファイルパス
            output_path: テキスト出力パス（Noneの場合は返り値のみ）
        
        Returns:
            抽出されたテキスト
        """
        print(f"PDFを画像に変換中: {pdf_path}")
        
        # PDFを画像に変換
        images = convert_from_path(pdf_path, dpi=300)
        
        all_text = []
        total_pages = len(images)
        
        for i, image in enumerate(images, 1):
            print(f"ページ {i}/{total_pages} を処理中...")
            
            # OCR実行
            text = pytesseract.image_to_string(
                image,
                lang=self.language,
                config=self.tesseract_config
            )
            
            all_text.append(f"--- ページ {i} ---\n")
            all_text.append(text)
            all_text.append("\n\n")
        
        result_text = "".join(all_text)
        
        # ファイルに保存
        if output_path:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(result_text)
            
            print(f"OCR結果を保存: {output_path}")
        
        return result_text
    
    def ocr_pdf_searchable(self, pdf_path: str, output_pdf: str):
        """
        検索可能なPDFを作成（OCRmyPDFを使用）
        
        Args:
            pdf_path: 入力PDFファイルパス
            output_pdf: 出力PDFファイルパス
        """
        import subprocess
        
        output_path = Path(output_pdf)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        print(f"検索可能なPDFを作成中: {pdf_path}")
        
        cmd = [
            'ocrmypdf',
            '-l', self.language,
            '--force-ocr',
            '--optimize', '1',
            pdf_path,
            output_pdf
        ]
        
        try:
            result = subprocess.run(cmd, check=True, capture_output=True, text=True)
            print(f"検索可能なPDFを作成: {output_pdf}")
        except subprocess.CalledProcessError as e:
            print(f"エラー: {e.stderr}")
            raise


def main():
    """メイン処理"""
    import argparse
    
    parser = argparse.ArgumentParser(description='TesseractでOCR処理')
    parser.add_argument('input', help='入力ファイル（画像またはPDF）')
    parser.add_argument('-o', '--output', help='出力テキストファイル')
    parser.add_argument('-s', '--searchable', help='検索可能なPDFを作成（入力がPDFの場合）')
    
    args = parser.parse_args()
    
    input_path = Path(args.input)
    if not input_path.exists():
        print(f"エラー: ファイルが見つかりません: {input_path}")
        sys.exit(1)
    
    ocr = TesseractOCR()
    
    # 出力パスを決定
    if args.output:
        output_path = args.output
    else:
        config = get_config()
        output_dir = config.get_output_dir('ocr_results')
        output_path = output_dir / f"{input_path.stem}_tesseract.txt"
    
    # 処理実行
    if input_path.suffix.lower() == '.pdf':
        if args.searchable:
            ocr.ocr_pdf_searchable(str(input_path), args.searchable)
        else:
            text = ocr.ocr_pdf(str(input_path), str(output_path))
            print(f"\n抽出されたテキスト（最初の500文字）:\n{text[:500]}...")
    else:
        text = ocr.ocr_image(str(input_path))
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(text)
        print(f"OCR結果を保存: {output_path}")
        print(f"\n抽出されたテキスト:\n{text}")


if __name__ == "__main__":
    main()
