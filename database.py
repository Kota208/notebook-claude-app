"""
Knowledge Keeper - データベース操作モジュール
SQLiteを使用したデータ永続化を管理
"""

import sqlite3
import json
import hashlib
import pandas as pd
from datetime import datetime
from typing import Optional, List, Dict, Any
from config import Config

class Database:
    """データベース操作クラス"""
    
    def __init__(self, db_path: str = Config.DB_NAME):
        """
        データベースの初期化
        
        Args:
            db_path: データベースファイルのパス
        """
        self.db_path = db_path
        self.init_db()
    
    def get_connection(self) -> sqlite3.Connection:
        """データベース接続を取得"""
        return sqlite3.connect(self.db_path)
    
    def init_db(self) -> None:
        """データベースとテーブルの初期化"""
        conn = self.get_connection()
        c = conn.cursor()
        
        # memosテーブルの作成
        c.execute('''
            CREATE TABLE IF NOT EXISTS memos (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                category TEXT,
                tags TEXT,
                created_at TIMESTAMP,
                updated_at TIMESTAMP,
                is_favorite INTEGER DEFAULT 0,
                template_used TEXT
            )
        ''')
        
        # tagsテーブルの作成（タグの統計用）
        c.execute('''
            CREATE TABLE IF NOT EXISTS tags (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                usage_count INTEGER DEFAULT 1,
                last_used TIMESTAMP
            )
        ''')
        
        # インデックスの作成
        c.execute('''
            CREATE INDEX IF NOT EXISTS idx_memos_created_at 
            ON memos(created_at DESC)
        ''')
        
        c.execute('''
            CREATE INDEX IF NOT EXISTS idx_memos_category 
            ON memos(category)
        ''')
        
        c.execute('''
            CREATE INDEX IF NOT EXISTS idx_memos_is_favorite 
            ON memos(is_favorite)
        ''')
        
        conn.commit()
        conn.close()
    
    def generate_memo_id(self, title: str) -> str:
        """メモのユニークIDを生成"""
        unique_string = f"{title}{datetime.now().isoformat()}"
        return hashlib.md5(unique_string.encode()).hexdigest()[:8]
    
    def save_memo(self, 
                  title: str, 
                  content: str, 
                  category: str, 
                  tags: List[str],
                  template_used: Optional[str] = None) -> str:
        """
        メモを保存
        
        Args:
            title: メモのタイトル
            content: メモの内容
            category: カテゴリ
            tags: タグのリスト
            template_used: 使用したテンプレート
            
        Returns:
            生成されたメモID
        """
        conn = self.get_connection()
        c = conn.cursor()
        
        memo_id = self.generate_memo_id(title)
        created_at = datetime.now()
        tags_json = json.dumps(tags, ensure_ascii=False)
        
        c.execute('''
            INSERT INTO memos (id, title, content, category, tags, created_at, updated_at, is_favorite, template_used)
            VALUES (?, ?, ?, ?, ?, ?, ?, 0, ?)
        ''', (memo_id, title, content, category, tags_json, created_at, created_at, template_used))
        
        # タグの使用回数を更新
        for tag in tags:
            self.update_tag_usage(c, tag)
        
        conn.commit()
        conn.close()
        
        return memo_id
    
    def update_tag_usage(self, cursor: sqlite3.Cursor, tag: str) -> None:
        """タグの使用回数を更新"""
        cursor.execute('''
            INSERT INTO tags (name, usage_count, last_used)
            VALUES (?, 1, ?)
            ON CONFLICT(name) DO UPDATE SET
            usage_count = usage_count + 1,
            last_used = ?
        ''', (tag, datetime.now(), datetime.now()))
    
    def update_memo(self,
                    memo_id: str,
                    title: Optional[str] = None,
                    content: Optional[str] = None,
                    category: Optional[str] = None,
                    tags: Optional[List[str]] = None) -> bool:
        """
        メモを更新
        
        Args:
            memo_id: メモID
            title: 新しいタイトル
            content: 新しい内容
            category: 新しいカテゴリ
            tags: 新しいタグリスト
            
        Returns:
            更新成功の可否
        """
        conn = self.get_connection()
        c = conn.cursor()
        
        # 現在のメモを取得
        c.execute("SELECT * FROM memos WHERE id = ?", (memo_id,))
        memo = c.fetchone()
        
        if not memo:
            conn.close()
            return False
        
        # 更新クエリの構築
        updates = []
        params = []
        
        if title is not None:
            updates.append("title = ?")
            params.append(title)
        
        if content is not None:
            updates.append("content = ?")
            params.append(content)
        
        if category is not None:
            updates.append("category = ?")
            params.append(category)
        
        if tags is not None:
            updates.append("tags = ?")
            params.append(json.dumps(tags, ensure_ascii=False))
        
        updates.append("updated_at = ?")
        params.append(datetime.now())
        
        params.append(memo_id)
        
        query = f"UPDATE memos SET {', '.join(updates)} WHERE id = ?"
        c.execute(query, params)
        
        conn.commit()
        conn.close()
        
        return True
    
    def get_memos(self,
                  search_keyword: Optional[str] = None,
                  search_tags: Optional[str] = None,
                  date_from: Optional[datetime] = None,
                  date_to: Optional[datetime] = None,
                  category: Optional[str] = None) -> pd.DataFrame:
        """
        メモを検索・取得
        
        Args:
            search_keyword: 検索キーワード
            search_tags: 検索タグ
            date_from: 開始日
            date_to: 終了日
            category: カテゴリフィルター
            
        Returns:
            検索結果のDataFrame
        """
        conn = self.get_connection()
        
        query = "SELECT * FROM memos WHERE 1=1"
        params = []
        
        if search_keyword:
            query += " AND (title LIKE ? OR content LIKE ?)"
            params.extend([f"%{search_keyword}%", f"%{search_keyword}%"])
        
        if search_tags:
            query += " AND tags LIKE ?"
            params.append(f"%{search_tags}%")
        
        if date_from:
            query += " AND DATE(created_at) >= ?"
            params.append(date_from.strftime('%Y-%m-%d'))
        
        if date_to:
            query += " AND DATE(created_at) <= ?"
            params.append(date_to.strftime('%Y-%m-%d'))
        
        if category:
            query += " AND category = ?"
            params.append(category)
        
        query += " ORDER BY created_at DESC"
        
        df = pd.read_sql_query(query, conn, params=params)
        conn.close()
        
        if not df.empty:
            df['tags'] = df['tags'].apply(lambda x: json.loads(x) if x else [])
        
        return df
    
    def get_memo_by_id(self, memo_id: str) -> Optional[Dict[str, Any]]:
        """特定のメモを取得"""
        conn = self.get_connection()
        c = conn.cursor()
        
        c.execute("SELECT * FROM memos WHERE id = ?", (memo_id,))
        row = c.fetchone()
        conn.close()
        
        if row:
            columns = [description[0] for description in c.description]
            memo = dict(zip(columns, row))
            memo['tags'] = json.loads(memo['tags']) if memo['tags'] else []
            return memo
        
        return None
    
    def toggle_favorite(self, memo_id: str) -> bool:
        """お気に入りの切り替え"""
        conn = self.get_connection()
        c = conn.cursor()
        
        c.execute(
            "UPDATE memos SET is_favorite = 1 - is_favorite WHERE id = ?", 
            (memo_id,)
        )
        
        conn.commit()
        success = c.rowcount > 0
        conn.close()
        
        return success
    
    def delete_memo(self, memo_id: str) -> bool:
        """メモを削除"""
        conn = self.get_connection()
        c = conn.cursor()
        
        c.execute("DELETE FROM memos WHERE id = ?", (memo_id,))
        
        conn.commit()
        success = c.rowcount > 0
        conn.close()
        
        return success
    
    def get_statistics(self) -> Dict[str, Any]:
        """統計情報を取得"""
        conn = self.get_connection()
        c = conn.cursor()
        
        # 総メモ数
        c.execute("SELECT COUNT(*) FROM memos")
        total_memos = c.fetchone()[0]
        
        # お気に入り数
        c.execute("SELECT COUNT(*) FROM memos WHERE is_favorite = 1")
        favorite_count = c.fetchone()[0]
        
        # カテゴリ別統計
        c.execute("""
            SELECT category, COUNT(*) as count 
            FROM memos 
            GROUP BY category 
            ORDER BY count DESC
        """)
        category_stats = c.fetchall()
        
        # 人気タグ（上位10個）
        c.execute("""
            SELECT name, usage_count 
            FROM tags 
            ORDER BY usage_count DESC 
            LIMIT 10
        """)
        popular_tags = c.fetchall()
        
        conn.close()
        
        return {
            'total_memos': total_memos,
            'favorite_count': favorite_count,
            'category_stats': category_stats,
            'popular_tags': popular_tags
        }
    
    def get_related_memos(self, memo_id: str, limit: int = 5) -> pd.DataFrame:
        """関連するメモを取得"""
        memo = self.get_memo_by_id(memo_id)
        if not memo:
            return pd.DataFrame()
        
        # タグベースで関連メモを検索
        related_memos = pd.DataFrame()
        
        if memo['tags']:
            tag_conditions = " OR ".join([f"tags LIKE '%{tag}%'" for tag in memo['tags']])
            query = f"""
                SELECT * FROM memos 
                WHERE id != ? AND ({tag_conditions})
                ORDER BY created_at DESC
                LIMIT ?
            """
            
            conn = self.get_connection()
            related_memos = pd.read_sql_query(query, conn, params=[memo_id, limit])
            conn.close()
            
            if not related_memos.empty:
                related_memos['tags'] = related_memos['tags'].apply(
                    lambda x: json.loads(x) if x else []
                )
        
        return related_memos