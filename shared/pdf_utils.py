"""PDF操作ユーティリティ"""
from pathlib import Path
from typing import List
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
import io


class PDFGenerator:
    """画像からPDFを生成するクラス"""
    
    def __init__(self, output_path: str, quality: int = 85):
        """
        初期化
        
        Args:
            output_path: 出力PDFパス
            quality: JPEG品質（1-100）
        """
        self.output_path = Path(output_path)
        self.quality = quality
    
    def create_pdf_from_images(self, image_paths: List[str], dpi: int = 300, fit_to_page: bool = True):
        """
        画像リストからPDFを作成
        
        Args:
            image_paths: 画像ファイルパスのリスト
            dpi: 解像度
            fit_to_page: Trueの場合A4サイズに合わせる、Falseの場合画像サイズに合わせる
        """
        if not image_paths:
            raise ValueError("画像パスが指定されていません")
        
        # 出力ディレクトリを作成
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        
        if fit_to_page:
            # 従来通り、A4サイズ固定
            c = canvas.Canvas(str(self.output_path), pagesize=A4)
            page_width, page_height = A4
            
            for image_path in image_paths:
                img = Image.open(image_path)
                
                # 画像をRGBモードに変換（必要に応じて）
                if img.mode not in ('RGB', 'L'):
                    img = img.convert('RGB')
                
                # 画像のアスペクト比を維持してA4サイズに収める
                img_width, img_height = img.size
                aspect_ratio = img_width / img_height
                
                if aspect_ratio > (page_width / page_height):
                    # 横長の画像
                    draw_width = page_width
                    draw_height = page_width / aspect_ratio
                else:
                    # 縦長の画像
                    draw_height = page_height
                    draw_width = page_height * aspect_ratio
                
                # 中央揃え
                x = (page_width - draw_width) / 2
                y = (page_height - draw_height) / 2
                
                # 画像を圧縮してメモリ使用量を削減
                img_buffer = io.BytesIO()
                img.save(img_buffer, format='JPEG', quality=self.quality, optimize=True)
                img_buffer.seek(0)
                
                # PDFに画像を追加
                img_reader = ImageReader(img_buffer)
                c.drawImage(img_reader, x, y, width=draw_width, height=draw_height)
                c.showPage()
        else:
            # 画像サイズに合わせてPDFページサイズを設定（余白なし）
            c = None
            
            for idx, image_path in enumerate(image_paths):
                img = Image.open(image_path)
                
                # 画像をRGBモードに変換（必要に応じて）
                if img.mode not in ('RGB', 'L'):
                    img = img.convert('RGB')
                
                # 画像のサイズをポイント単位に変換（72 dpi基準）
                img_width, img_height = img.size
                page_width = img_width * 72 / dpi
                page_height = img_height * 72 / dpi
                
                # 最初のページでキャンバスを作成
                if c is None:
                    c = canvas.Canvas(str(self.output_path), pagesize=(page_width, page_height))
                
                # ページサイズを設定
                c.setPageSize((page_width, page_height))
                
                # 画像を圧縮してメモリ使用量を削減
                img_buffer = io.BytesIO()
                img.save(img_buffer, format='JPEG', quality=self.quality, optimize=True)
                img_buffer.seek(0)
                
                # PDFに画像を追加（余白なし、左下から画像全体）
                img_reader = ImageReader(img_buffer)
                c.drawImage(img_reader, 0, 0, width=page_width, height=page_height)
                c.showPage()
        
        # PDFを保存
        c.save()
        print(f"PDFを作成しました: {self.output_path}")
    
    @staticmethod
    def merge_pdfs(pdf_paths: List[str], output_path: str):
        """
        複数のPDFを結合
        
        Args:
            pdf_paths: PDFファイルパスのリスト
            output_path: 出力PDFパス
        """
        from pypdf import PdfMerger
        
        merger = PdfMerger()
        
        for pdf_path in pdf_paths:
            merger.append(pdf_path)
        
        merger.write(output_path)
        merger.close()
        print(f"PDFを結合しました: {output_path}")


def images_to_pdf(image_dir: str, output_pdf: str, pattern: str = "*.png", quality: int = 85, fit_to_page: bool = False):
    """
    ディレクトリ内の画像をPDFに変換
    
    Args:
        image_dir: 画像ディレクトリ
        output_pdf: 出力PDFパス
        pattern: 画像ファイルのパターン
        quality: JPEG品質
        fit_to_page: Trueの場合A4サイズに合わせる、Falseの場合画像サイズに合わせる（余白なし）
    """
    image_dir_path = Path(image_dir)
    image_files = sorted(image_dir_path.glob(pattern))
    
    if not image_files:
        print(f"警告: {image_dir} に {pattern} の画像が見つかりません")
        return
    
    image_paths = [str(f) for f in image_files]
    generator = PDFGenerator(output_pdf, quality=quality)
    generator.create_pdf_from_images(image_paths, fit_to_page=fit_to_page)
