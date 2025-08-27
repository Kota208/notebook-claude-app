"""
Knowledge Keeper - サイドバーコンポーネント
検索、フィルター、統計情報を表示
"""

import streamlit as st
from datetime import datetime, timedelta
from typing import Dict, Any
from config import Config

def render_sidebar(db) -> Dict[str, Any]:
    """
    サイドバーを描画
    
    Args:
        db: データベースインスタンス
        
    Returns:
        検索パラメータの辞書
    """
    with st.sidebar:
        st.markdown("## 🔍 検索・フィルター")
        
        # 検索機能
        search_keyword = st.text_input(
            "キーワード検索",
            placeholder="メモを検索...",
            help="タイトルと内容から検索します"
        )
        
        search_tags = st.text_input(
            "タグ検索",
            placeholder="タグで検索...",
            help="カンマ区切りで複数タグを指定できます"
        )
        
        # カテゴリフィルター
        st.markdown("### 📂 カテゴリ")
        categories = ['すべて'] + Config.CATEGORIES
        selected_category = st.selectbox(
            "カテゴリ選択",
            categories,
            label_visibility="collapsed"
        )
        
        if selected_category == 'すべて':
            selected_category = None
        
        # 日付フィルター
        st.markdown("### 📅 日付フィルター")
        
        # クイック選択
        date_range = st.selectbox(
            "期間選択",
            ["カスタム", "今日", "昨日", "今週", "今月", "過去3ヶ月", "過去1年"],
            label_visibility="collapsed"
        )
        
        date_from = None
        date_to = None
        
        if date_range == "カスタム":
            col1, col2 = st.columns(2)
            with col1:
                date_from = st.date_input("開始日", value=None)
            with col2:
                date_to = st.date_input("終了日", value=None)
        elif date_range == "今日":
            date_from = date_to = datetime.now().date()
        elif date_range == "昨日":
            date_from = date_to = (datetime.now() - timedelta(days=1)).date()
        elif date_range == "今週":
            date_from = (datetime.now() - timedelta(days=datetime.now().weekday())).date()
            date_to = datetime.now().date()
        elif date_range == "今月":
            date_from = datetime.now().replace(day=1).date()
            date_to = datetime.now().date()
        elif date_range == "過去3ヶ月":
            date_from = (datetime.now() - timedelta(days=90)).date()
            date_to = datetime.now().date()
        elif date_range == "過去1年":
            date_from = (datetime.now() - timedelta(days=365)).date()
            date_to = datetime.now().date()
        
        # お気に入りフィルター
        st.markdown("### ⭐ お気に入り")
        show_favorites = st.checkbox("お気に入りのみ表示")
        
        # 統計情報の表示
        render_statistics(db)
        
        # 検索パラメータを返す
        return {
            'keyword': search_keyword if search_keyword else None,
            'tags': search_tags if search_tags else None,
            'date_from': date_from,
            'date_to': date_to,
            'category': selected_category,
            'show_favorites': show_favorites
        }

def render_statistics(db):
    """統計情報を表示"""
    st.markdown("---")
    st.markdown("### 📊 統計情報")
    
    stats = db.get_statistics()
    
    # 基本統計
    col1, col2 = st.columns(2)
    with col1:
        st.metric("総メモ数", stats['total_memos'])
    with col2:
        st.metric("お気に入り", stats['favorite_count'])
    
    # カテゴリ分布
    if stats['category_stats']:
        st.markdown("**📂 カテゴリ分布:**")
        for category, count in stats['category_stats']:
            if category:  # Noneでない場合のみ表示
                # プログレスバーで視覚化
                progress = count / stats['total_memos'] if stats['total_memos'] > 0 else 0
                st.progress(progress)
                st.caption(f"{category}: {count}件")
    
    # 人気タグ（上位5個）
    if stats['popular_tags']:
        st.markdown("**🏷️ 人気タグ TOP5:**")
        for i, (tag_name, usage_count) in enumerate(stats['popular_tags'][:5], 1):
            st.write(f"{i}. #{tag_name} ({usage_count}回)")
    
    # 今日の振り返り（ランダムメモ）
    render_daily_review(db)

def render_daily_review(db):
    """今日の振り返り機能"""
    st.markdown("---")
    st.markdown("### 💡 今日の振り返り")
    
    if st.button("ランダムにメモを表示", use_container_width=True):
        memos = db.get_memos()
        
        if not memos.empty:
            import random
            random_memo = memos.sample(n=1).iloc[0]
            
            st.info(f"**{random_memo['title']}**")
            st.caption(f"作成日: {random_memo['created_at'][:10]}")
            
            # 内容の一部を表示
            content_preview = random_memo['content'][:100]
            if len(random_memo['content']) > 100:
                content_preview += "..."
            st.write(content_preview)
            
            # タグ表示
            if random_memo['tags']:
                tags_str = ' '.join([f"#{tag}" for tag in random_memo['tags']])
                st.caption(tags_str)
        else:
            st.warning("メモがまだありません")