"""
Knowledge Keeper - 設定ファイル
アプリケーションの各種設定を管理
"""

import os
from datetime import datetime

class Config:
    """アプリケーション設定クラス"""
    
    # アプリ基本情報
    APP_TITLE = "Knowledge Keeper"
    APP_ICON = "📝"
    APP_DESCRIPTION = "質の高いインプットを記録し、アウトプットにつなげる"
    FOOTER_TEXT = "Knowledge Keeper - あなたの知識を整理し、アイデアを育てる"
    
    # データベース設定
    DB_NAME = os.getenv("DB_NAME", "memos.db")
    DB_TYPE = os.getenv("DB_TYPE", "sqlite")  # sqlite, postgresql
    
    # PostgreSQL設定（本番環境用）
    PG_HOST = os.getenv("PG_HOST", "localhost")
    PG_PORT = os.getenv("PG_PORT", "5432")
    PG_USER = os.getenv("PG_USER", "user")
    PG_PASSWORD = os.getenv("PG_PASSWORD", "password")
    PG_DATABASE = os.getenv("PG_DATABASE", "knowledge_keeper")
    
    # UI設定
    ITEMS_PER_PAGE = 10
    MAX_CONTENT_PREVIEW = 200
    
    # カテゴリ設定
    CATEGORIES = [
        "📚 読書",
        "🎥 動画",
        "🌐 記事",
        "💭 思考",
        "📊 仕事",
        "💡 アイデア",
        "📝 メモ",
        "その他"
    ]
    
    # テンプレート設定
    TEMPLATES = {
        "📚 読書": {
            "title_prefix": "【読書】",
            "content_template": """## 書籍情報
- 著者：
- 出版社：
- 読了日：

## キーポイント
1. 

## 感想・気づき


## アクションアイテム
- [ ] 
"""
        },
        "🎥 動画": {
            "title_prefix": "【動画】",
            "content_template": """## 動画情報
- チャンネル/講師：
- URL：
- 視聴日：

## 要約


## 学んだこと
1. 

## 実践したいこと
- [ ] 
"""
        },
        "🌐 記事": {
            "title_prefix": "【記事】",
            "content_template": """## 記事情報
- サイト名：
- URL：
- 著者：

## 要点


## 感想


## 関連リンク
- 
"""
        },
        "💭 思考": {
            "title_prefix": "【思考】",
            "content_template": """## テーマ


## 考察


## 結論


## 次のアクション
- [ ] 
"""
        },
        "📊 仕事": {
            "title_prefix": "【仕事】",
            "content_template": """## 概要


## タスク
- [ ] 

## 進捗


## 課題・懸念点


## 次のステップ
- [ ] 
"""
        },
        "💡 アイデア": {
            "title_prefix": "【アイデア】",
            "content_template": """## アイデアの概要


## 背景・きっかけ


## 詳細


## メリット・価値


## 実現に必要なこと
- [ ] 
"""
        }
    }
    
    # カラーテーマ（Rollbahnインスパイア）
    COLORS = {
        'background': '#FAF8F3',      # オフホワイト（紙質感）
        'sidebar': '#8B6F47',          # ブラウン（革装丁）
        'primary': '#5D4E37',          # ダークブラウン
        'secondary': '#D4A574',        # ライトブラウン
        'text': '#3E3E3E',             # チャコールグレー
        'grid_line': '#E5E5E5',        # 罫線グレー
        'success': '#4CAF50',          # 成功（緑）
        'error': '#F44336',            # エラー（赤）
        'warning': '#FF9800',          # 警告（オレンジ）
        'info': '#2196F3'              # 情報（青）
    }
    
    # 検索設定
    SEARCH_MIN_LENGTH = 2  # 最小検索文字数
    
    # エクスポート設定
    EXPORT_FORMATS = ['Markdown', 'PDF', 'JSON', 'CSV']
    
    # 開発設定
    DEBUG = os.getenv("DEBUG", "False").lower() == "true"
    
    # タグの推奨リスト（初期値）
    SUGGESTED_TAGS = [
        "重要",
        "アイデア",
        "TODO",
        "参考",
        "学習",
        "仕事",
        "プライベート",
        "レビュー",
        "共有",
        "アーカイブ"
    ]
    
    # 日付フォーマット
    DATE_FORMAT = "%Y/%m/%d"
    DATETIME_FORMAT = "%Y/%m/%d %H:%M"
    
    # ファイルアップロード設定
    MAX_UPLOAD_SIZE = 10  # MB
    ALLOWED_FILE_TYPES = ['txt', 'md', 'csv', 'json']
    
    # セキュリティ設定
    SESSION_TIMEOUT = 3600  # 秒（1時間）
    MAX_LOGIN_ATTEMPTS = 5
    
    # バックアップ設定
    BACKUP_ENABLED = True
    BACKUP_INTERVAL = 86400  # 秒（24時間）
    BACKUP_PATH = "backups/"
    MAX_BACKUP_FILES = 7  # 保持する最大バックアップ数
    
    @classmethod
    def get_db_url(cls):
        """データベースURLを取得"""
        if cls.DB_TYPE == "postgresql":
            return f"postgresql://{cls.PG_USER}:{cls.PG_PASSWORD}@{cls.PG_HOST}:{cls.PG_PORT}/{cls.PG_DATABASE}"
        return cls.DB_NAME
    
    @classmethod
    def get_template_names(cls):
        """テンプレート名のリストを取得"""
        return list(cls.TEMPLATES.keys())
    
    @classmethod
    def get_template(cls, name):
        """指定されたテンプレートを取得"""
        return cls.TEMPLATES.get(name, {})
    
    @classmethod
    def validate_settings(cls):
        """設定の妥当性を検証"""
        errors = []
        
        # ページあたりのアイテム数チェック
        if cls.ITEMS_PER_PAGE < 1 or cls.ITEMS_PER_PAGE > 100:
            errors.append("ITEMS_PER_PAGE must be between 1 and 100")
        
        # プレビュー長さチェック
        if cls.MAX_CONTENT_PREVIEW < 50 or cls.MAX_CONTENT_PREVIEW > 1000:
            errors.append("MAX_CONTENT_PREVIEW must be between 50 and 1000")
        
        # カテゴリが空でないかチェック
        if not cls.CATEGORIES:
            errors.append("CATEGORIES cannot be empty")
        
        # カラー設定が有効かチェック
        required_colors = ['background', 'sidebar', 'primary', 'secondary', 'text']
        for color in required_colors:
            if color not in cls.COLORS:
                errors.append(f"Missing required color: {color}")
        
        return errors
    
    @classmethod
    def get_env_info(cls):
        """環境情報を取得（デバッグ用）"""
        return {
            "DB_TYPE": cls.DB_TYPE,
            "DB_NAME": cls.DB_NAME,
            "DEBUG": cls.DEBUG,
            "BACKUP_ENABLED": cls.BACKUP_ENABLED,
            "ITEMS_PER_PAGE": cls.ITEMS_PER_PAGE
        }
    
    @classmethod
    def load_from_env(cls):
        """環境変数から設定を読み込み"""
        # 環境変数が設定されている場合、デフォルト値を上書き
        if os.getenv("APP_TITLE"):
            cls.APP_TITLE = os.getenv("APP_TITLE")
        
        if os.getenv("ITEMS_PER_PAGE"):
            try:
                cls.ITEMS_PER_PAGE = int(os.getenv("ITEMS_PER_PAGE"))
            except ValueError:
                pass  # デフォルト値を使用
        
        if os.getenv("MAX_CONTENT_PREVIEW"):
            try:
                cls.MAX_CONTENT_PREVIEW = int(os.getenv("MAX_CONTENT_PREVIEW"))
            except ValueError:
                pass  # デフォルト値を使用
        
        # カスタムカテゴリ（環境変数で追加）
        custom_categories = os.getenv("CUSTOM_CATEGORIES")
        if custom_categories:
            cls.CATEGORIES.extend(custom_categories.split(","))
    
    @classmethod
    def save_to_file(cls, filepath="config.json"):
        """設定をJSONファイルに保存"""
        import json
        
        config_data = {
            "APP_TITLE": cls.APP_TITLE,
            "APP_ICON": cls.APP_ICON,
            "APP_DESCRIPTION": cls.APP_DESCRIPTION,
            "ITEMS_PER_PAGE": cls.ITEMS_PER_PAGE,
            "MAX_CONTENT_PREVIEW": cls.MAX_CONTENT_PREVIEW,
            "CATEGORIES": cls.CATEGORIES,
            "COLORS": cls.COLORS,
            "SUGGESTED_TAGS": cls.SUGGESTED_TAGS
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(config_data, f, ensure_ascii=False, indent=2)
    
    @classmethod
    def load_from_file(cls, filepath="config.json"):
        """JSONファイルから設定を読み込み"""
        import json
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                config_data = json.load(f)
            
            # 設定を更新
            for key, value in config_data.items():
                if hasattr(cls, key):
                    setattr(cls, key, value)
            
            return True
        except FileNotFoundError:
            return False
        except json.JSONDecodeError:
            return False

# 起動時に環境変数から設定を読み込み
Config.load_from_env()