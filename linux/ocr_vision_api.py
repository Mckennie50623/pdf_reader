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
            # プロジェクトルートを基準にパスを解決
            project_root = Path(__file__).parent.parent
            creds_path = project_root / self.credentials_path
            if creds_path.exists():
                os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = str(creds_path.absolute())
                print(f"認証情報ファイルを設定: {creds_path.absolute()}")
            else:
                print(f"警告: 認証情報ファイルが見つかりません: {creds_path.absolute()}")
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
            # 横書きの場合も document_text_detection を使用（座標情報を取得するため）
            response = self.client.document_text_detection(image=image)
        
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
            'full_text_annotation': response.full_text_annotation  # 常に取得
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
    
    def ocr_pdf_searchable(self, pdf_path: str, output_pdf: str):
        """
        検索可能なPDFを作成（Vision APIのOCR結果を使用）
        
        Args:
            pdf_path: 入力PDFファイルパス
            output_pdf: 出力PDFファイルパス
        """
        from pypdf import PdfReader, PdfWriter
        from reportlab.pdfgen import canvas
        from reportlab.lib.colors import Color
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        import io
        
        # 日本語フォントを登録
        japanese_font_name = "JapaneseFont"
        japanese_font_paths = [
            # IPAフォント（TTF形式、reportlabで直接使用可能）
            "/usr/share/fonts/truetype/fonts-japanese-gothic.ttf",
            "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf",
            "/usr/share/fonts/opentype/ipaexfont-gothic/ipaexg.ttf",
            "/usr/share/fonts/truetype/takao-gothic/TakaoPGothic.ttf",
            # Noto CJK（TTCファイル - reportlabで直接サポートされていない）
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
            "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
            # その他のフォント
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.otf",
            "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",  # フォールバック
        ]
        
        japanese_font_registered = False
        for font_path in japanese_font_paths:
            if os.path.exists(font_path):
                try:
                    pdfmetrics.registerFont(TTFont(japanese_font_name, font_path))
                    japanese_font_registered = True
                    print(f"日本語フォントを登録しました: {font_path}")
                    break
                except Exception as e:
                    print(f"警告: フォントの登録に失敗しました ({font_path}): {e}")
                    continue
        
        if not japanese_font_registered:
            print("警告: 日本語フォントが見つかりませんでした。Helveticaを使用します。")
            print("日本語フォントをインストールするには: sudo apt-get install fonts-noto-cjk")
            japanese_font_name = "Helvetica"
        
        print(f"検索可能なPDFを作成中: {pdf_path}")
        
        # PDFを画像に変換
        images = convert_from_path(pdf_path, dpi=300)
        
        # 元のPDFを読み込み
        reader = PdfReader(pdf_path)
        writer = PdfWriter()
        
        total_pages = len(images)
        
        for page_num, image in enumerate(images, 1):
            print(f"ページ {page_num}/{total_pages} を処理中...")
            
            # 一時ファイルに保存
            temp_image_path = f"/tmp/temp_page_{page_num}.png"
            image.save(temp_image_path)
            
            try:
                # OCR実行（full_text_annotationを取得するため）
                result = self.ocr_image(temp_image_path)
                
                # 元のページを取得
                page = reader.pages[page_num - 1]
                
                # ページサイズを取得
                page_width = float(page.mediabox.width)
                page_height = float(page.mediabox.height)
                
                # 画像サイズ
                img_width, img_height = image.size
                
                # スケールファクターを計算
                scale_x = page_width / img_width
                scale_y = page_height / img_height
                
                # テキストレイヤーを追加するためのPDFを作成
                packet = io.BytesIO()
                can = canvas.Canvas(packet, pagesize=(page_width, page_height))
                
                # full_text_annotationから座標情報を取得
                full_annotation = result.get('full_text_annotation')
                text_count = 0
                
                if full_annotation:
                    for page_annotation in full_annotation.pages:
                        for block in page_annotation.blocks:
                            for paragraph in block.paragraphs:
                                for word in paragraph.words:
                                    # 単語のテキストを取得
                                    word_text = ''.join([symbol.text for symbol in word.symbols])
                                    if not word_text.strip():
                                        continue
                                    
                                    # バウンディングボックスを取得
                                    vertices = word.bounding_box.vertices
                                    if len(vertices) >= 2:
                                        # 左上の座標を取得（Vision APIの座標系）
                                        x0 = vertices[0].x
                                        y0 = vertices[0].y
                                        
                                        # 右下の座標を取得
                                        if len(vertices) >= 4:
                                            x1 = vertices[2].x
                                            y1 = vertices[2].y
                                        elif len(vertices) >= 3:
                                            x1 = vertices[1].x
                                            y1 = vertices[1].y
                                        else:
                                            x1 = x0
                                            y1 = y0
                                        
                                        # 座標をPDF座標系に変換（Vision APIは左上が原点、PDFは左下が原点）
                                        pdf_x = x0 * scale_x
                                        # Y軸を反転（画像の高さからy座標を引いて、PDF座標系に変換）
                                        pdf_y = page_height - (y1 * scale_y)
                                        
                                        # テキストの高さを計算
                                        text_height = max(8, (y1 - y0) * scale_y)
                                        
                                        # テキストを配置（検索可能にするため、完全に透明な色で配置）
                                        # 注意: alpha=0にすると検索できない場合があるため、非常に薄い色を使用
                                        can.setFillColor(Color(0, 0, 0, alpha=0.0001))
                                        can.setFont(japanese_font_name, text_height)
                                        can.drawString(pdf_x, pdf_y, word_text)
                                        text_count += 1
                
                if text_count == 0:
                    # full_text_annotationがない、またはテキストが見つからない場合
                    print(f"警告: ページ {page_num} でテキストが見つかりませんでした")
                    # フォールバック: テキスト全体を配置
                    text = result.get('text', '')
                    if text:
                        can.setFillColor(Color(0, 0, 0, alpha=0.0001))
                        can.setFont(japanese_font_name, 12)
                        lines = text.split('\n')
                        y_pos = page_height - 50
                        for line in lines[:50]:
                            if line.strip():
                                can.drawString(10, y_pos, line[:100])
                                y_pos -= 15
                                if y_pos < 50:
                                    break
                else:
                    print(f"  テキスト {text_count} 単語を配置しました")
                can.save()
                packet.seek(0)
                text_pdf = PdfReader(packet)
                text_page = text_pdf.pages[0]
                
                # 元のページとテキストページをマージ
                page.merge_page(text_page)
                writer.add_page(page)
                
            finally:
                # 一時ファイル削除
                if os.path.exists(temp_image_path):
                    os.remove(temp_image_path)
        
        # 出力PDFを保存
        output_path = Path(output_pdf)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_pdf, 'wb') as f:
            writer.write(f)
        
        print(f"検索可能なPDFを作成しました: {output_pdf}")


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
