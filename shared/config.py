"""設定管理モジュール"""
import os
import yaml
from pathlib import Path
from typing import Dict, Any


class Config:
    """設定管理クラス"""
    
    def __init__(self, config_path: str = "config.yaml"):
        """
        初期化
        
        Args:
            config_path: 設定ファイルのパス
        """
        self.config_path = Path(config_path)
        self.config = self._load_config()
        self._ensure_directories()
    
    def _load_config(self) -> Dict[str, Any]:
        """設定ファイルを読み込む"""
        if not self.config_path.exists():
            raise FileNotFoundError(f"設定ファイルが見つかりません: {self.config_path}")
        
        with open(self.config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    
    def _ensure_directories(self):
        """必要なディレクトリを作成"""
        output_config = self.config.get('output', {})
        for dir_path in output_config.values():
            Path(dir_path).mkdir(parents=True, exist_ok=True)
        
        # ログディレクトリも作成
        log_file = self.config.get('logging', {}).get('file')
        if log_file:
            Path(log_file).parent.mkdir(parents=True, exist_ok=True)
    
    def get(self, key: str, default=None):
        """
        設定値を取得
        
        Args:
            key: 設定キー（ドット記法対応: "ocr.default_method"）
            default: デフォルト値
        
        Returns:
            設定値
        """
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        
        return value
    
    def get_output_dir(self, output_type: str) -> Path:
        """
        出力ディレクトリのパスを取得
        
        Args:
            output_type: 出力タイプ (screenshots, pdfs, ocr_results)
        
        Returns:
            出力ディレクトリのPath
        """
        dir_path = self.get(f'output.{output_type}')
        if dir_path:
            return Path(dir_path)
        raise ValueError(f"不明な出力タイプ: {output_type}")


# グローバル設定インスタンス
_config = None


def get_config() -> Config:
    """グローバル設定インスタンスを取得"""
    global _config
    if _config is None:
        _config = Config()
    return _config
