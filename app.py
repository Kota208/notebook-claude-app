"""
Knowledge Keeper - メインアプリケーション
質の高いインプットを記録し、アウトプットにつなげるメモアプリ
"""

import streamlit as st
from datetime import datetime

# 内部モジュール
from config import Config
from styles import load_custom_css
from database import Database
from components.sidebar import render_sidebar
from components.memo_form import render_memo_form
from components.timeline import render_timeline

# ページ設定
st.set_page_config(
    page_title=Config.APP_TITLE,
    page_icon=Config.APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded"
)

# カスタムCSS適用
load_custom_css()

# データベース初期化
db = Database()

# セッション状態の初期化
def init_session_state():
    """セッション状態の初期化"""
    if 'show_form' not in st.session_state:
        st.session_state.show_form = False
    if 'current_page' not in st.session_state:
        st.session_state.current_page = 1
    if 'search_params' not in st.session_state:
        st.session_state.search_params = {
            'keyword': None,
            'tags': None,
            'date_from': None,
            'date_to': None,
            'show_favorites': False
        }

def main():
    """メインアプリケーション"""
    
    # セッション状態初期化
    init_session_state()
    
    # サイドバー描画（検索・フィルター機能）
    search_params = render_sidebar(db)
    st.session_state.search_params = search_params
    
    # メインエリア
    st.title(f"{Config.APP_ICON} {Config.APP_TITLE}")
    st.markdown(Config.APP_DESCRIPTION)
    
    # 新規メモ作成ボタン
    col1, col2, col3 = st.columns([1, 1, 4])
    with col1:
        if st.button("➕ 新規メモ作成", use_container_width=True):
            st.session_state.show_form = not st.session_state.show_form
    
    # メモ作成フォーム
    if st.session_state.show_form:
        render_memo_form(db)
    
    st.markdown("---")
    
    # タイムライン表示
    st.markdown("## 📋 タイムライン")
    
    # メモの取得と表示
    memos = db.get_memos(
        search_keyword=search_params['keyword'],
        search_tags=search_params['tags'],
        date_from=search_params['date_from'],
        date_to=search_params['date_to'],
        category=search_params.get('category')  # カテゴリフィルターを追加
    )
    
    # お気に入りフィルター
    if search_params['show_favorites'] and not memos.empty:
        memos = memos[memos['is_favorite'] == 1]
    
    # タイムライン描画
    render_timeline(memos, db)
    
    # フッター
    st.markdown("---")
    st.markdown(
        f"<center><small>{Config.FOOTER_TEXT}</small></center>",
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()