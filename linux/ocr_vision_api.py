"""Google Cloud Vision APIを使用したOCR処理"""
import sys
import os
from pathlib import Path
from typing import List
from google.cloud import vision
from pdf2image import convert_from_path

# プロジェクトルートをパスに追加
sys.path.insert(0, str(Path(__file__).parent.parent))

from shared.config import get_config


class VisionAPIError(Exception):
    """Vision API エラー"""
    pass


class VisionAPIOCR:
    """Google Cloud Vision API OCRクラス"""
    
    def __init__(self):
        """初期化"""
        self.config = get_config()
        self.credentials_path = self.config.get('ocr.vision_api.credentials_path')
        self.detect_vertical = self.config.get('ocr.vision_api.detect_vertical_text', True)
        self.confidence_threshold = self.config.get('ocr.vision_api.confidence_threshold', 0.8)
        
        # 認証情報を設定
        if self.credentials_path:
            creds_path = Path(self.credentials_path)
            if creds_path.exists():
                os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = str(creds_path)
            else:
                print(f"警告: 認証情報ファイルが見つかりません: {creds_path}")
                print("環境変数 GOOGLE_APPLICATION_CREDENTIALS を使用します")
        
        try:
            self.client = vision.ImageAnnotatorClient()
        except Exception as e:
            raise VisionAPIError(f"Vision APIクライアントの初期化に失敗: {e}")
    
    def ocr_image(self, image_path: str) -> dict:
        """
        画像からテキストを抽出
        
        Args:
            image_path: 画像ファイルパス
        
        Returns:
            OCR結果（テキストとメタデータ）
        """
        with open(image_path, 'rb') as image_file:
            content = image_file.read()
        
        image = vision.Image(content=content)
        
        # テキスト検出を実行
        if self.detect_vertical:
            # 縦書き対応のため document_text_detection を使用
            response = self.client.document_text_detection(image=image)
        else:
            response = self.client.text_detection(image=image)
        
        if response.error.message:
            raise VisionAPIError(f"Vision API エラー: {response.error.message}")
        
        # 結果を整形
        if response.text_annotations:
            full_text = response.text_annotations[0].description
        else:
            full_text = ""
        
        return {
            'text': full_text,
            'annotations': response.text_annotations,
            'full_text_annotation': response.full_text_annotation if self.detect_vertical else None
        }
    
    def ocr_pdf(self, pdf_path: str, output_path: str = None) -> str:
        """
        PDFからテキストを抽出
        
        Args:
            pdf_path: PDFファイルパス
            output_path: テキスト出力パス
        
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
            
            # 一時ファイルに保存
            temp_image_path = f"/tmp/temp_page_{i}.png"
            image.save(temp_image_path)
            
            try:
                # OCR実行
                result = self.ocr_image(temp_image_path)
                text = result['text']
                
                all_text.append(f"--- ページ {i} ---\n")
                all_text.append(text)
                all_text.append("\n\n")
            finally:
                # 一時ファイル削除
                if os.path.exists(temp_image_path):
                    os.remove(temp_image_path)
        
        result_text = "".join(all_text)
        
        # ファイルに保存
        if output_path:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(result_text)
            
            print(f"OCR結果を保存: {output_path}")
        
        return result_text
    
    def analyze_text_structure(self, image_path: str) -> dict:
        """
        テキスト構造を分析（縦書き・横書きの判定など）
        
        Args:
            image_path: 画像ファイルパス
        
        Returns:
            分析結果
        """
        result = self.ocr_image(image_path)
        
        if not result['full_text_annotation']:
            return {'vertical_text_detected': False, 'blocks': []}
        
        full_annotation = result['full_text_annotation']
        blocks = []
        
        for page in full_annotation.pages:
            for block in page.blocks:
                # ブロックの方向を判定
                # 0度 = 横書き、-90度 = 縦書き（右から左）
                paragraphs_text = []
                for paragraph in block.paragraphs:
                    words = []
                    for word in paragraph.words:
                        word_text = ''.join([symbol.text for symbol in word.symbols])
                        words.append(word_text)
                    paragraphs_text.append(''.join(words))
                
                block_info = {
                    'text': ''.join(paragraphs_text),
                    'confidence': block.confidence,
                }
                blocks.append(block_info)
        
        return {
            'vertical_text_detected': self.detect_vertical,
            'blocks': blocks
        }


def main():
    """メイン処理"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Google Cloud Vision APIでOCR処理')
    parser.add_argument('input', help='入力ファイル（画像またはPDF）')
    parser.add_argument('-o', '--output', help='出力テキストファイル')
    parser.add_argument('-a', '--analyze', action='store_true', help='テキスト構造を分析')
    
    args = parser.parse_args()
    
    input_path = Path(args.input)
    if not input_path.exists():
        print(f"エラー: ファイルが見つかりません: {input_path}")
        sys.exit(1)
    
    try:
        ocr = VisionAPIOCR()
    except VisionAPIError as e:
        print(f"エラー: {e}")
        sys.exit(1)
    
    # 出力パスを決定
    if args.output:
        output_path = args.output
    else:
        config = get_config()
        output_dir = config.get_output_dir('ocr_results')
        output_path = output_dir / f"{input_path.stem}_vision_api.txt"
    
    # 処理実行
    if input_path.suffix.lower() == '.pdf':
        text = ocr.ocr_pdf(str(input_path), str(output_path))
        print(f"\n抽出されたテキスト（最初の500文字）:\n{text[:500]}...")
    else:
        if args.analyze:
            analysis = ocr.analyze_text_structure(str(input_path))
            print("\nテキスト構造分析:")
            print(f"縦書き検出: {analysis['vertical_text_detected']}")
            print(f"ブロック数: {len(analysis['blocks'])}")
            for i, block in enumerate(analysis['blocks'], 1):
                print(f"\nブロック {i}:")
                print(f"信頼度: {block['confidence']:.2f}")
                print(f"テキスト: {block['text'][:100]}...")
        
        result = ocr.ocr_image(str(input_path))
        text = result['text']
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(text)
        
        print(f"\nOCR結果を保存: {output_path}")
        print(f"\n抽出されたテキスト:\n{text}")


if __name__ == "__main__":
    main()
