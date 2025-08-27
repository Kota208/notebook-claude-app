"""
Knowledge Keeper - カスタムスタイル定義
Rollbahnメモ帳インスパイアのデザイン
"""

import streamlit as st
from config import Config

def load_custom_css():
    """カスタムCSSを適用"""
    colors = Config.COLORS
    
    css = f"""
    <style>
        /* メイン背景 */
        .main {{
            background-color: {colors['background']};
            font-family: 'Noto Sans JP', 'Helvetica Neue', Arial, sans-serif;
        }}
        
        /* サイドバー */
        .stSidebar {{
            background-color: {colors['sidebar']};
        }}
        
        .stSidebar .stMarkdown {{
            color: white;
        }}
        
        .stSidebar label {{
            color: white !important;
        }}
        
        .stSidebar .stDateInput label {{
            color: white !important;
        }}
        
        /* ボタンスタイル */
        .stButton > button {{
            background-color: {colors['secondary']};
            color: {colors['text']};
            border: none;
            border-radius: 5px;
            padding: 0.5rem 1rem;
            font-weight: 500;
            transition: all 0.3s ease;
        }}
        
        .stButton > button:hover {{
            background-color: {colors['primary']};
            color: white;
            transform: translateY(-2px);
            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
        }}
        
        /* メモカード */
        .memo-card {{
            background-color: white;
            border-left: 4px solid {colors['secondary']};
            padding: 20px;
            margin: 15px 0;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
            transition: all 0.3s ease;
        }}
        
        .memo-card:hover {{
            transform: translateX(5px);
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
        }}
        
        .memo-card h4 {{
            color: {colors['primary']};
            margin: 0 0 10px 0;
            font-size: 1.2em;
        }}
        
        .memo-card .memo-date {{
            color: #999;
            font-size: 0.85em;
            margin-bottom: 10px;
        }}
        
        .memo-card .memo-content {{
            color: {colors['text']};
            line-height: 1.6;
            margin-bottom: 10px;
        }}
        
        /* タグスタイル */
        .tag-item {{
            display: inline-block;
            background: linear-gradient(135deg, {colors['secondary']}20, {colors['secondary']}40);
            padding: 4px 10px;
            border-radius: 15px;
            margin-right: 5px;
            margin-bottom: 5px;
            font-size: 0.85em;
            color: {colors['primary']};
            border: 1px solid {colors['secondary']}50;
        }}
        
        /* お気に入りボタン */
        .favorite-btn {{
            background: none;
            border: none;
            font-size: 1.5em;
            cursor: pointer;
            transition: all 0.3s ease;
        }}
        
        .favorite-btn:hover {{
            transform: scale(1.2);
        }}
        
        .favorite-btn.active {{
            color: #FFD700;
        }}
        
        /* ヘッダー */
        h1, h2, h3 {{
            color: {colors['primary']};
            font-weight: 600;
        }}
        
        h1 {{
            border-bottom: 3px solid {colors['secondary']};
            padding-bottom: 10px;
            margin-bottom: 20px;
        }}
        
        /* フォーム要素 */
        .stTextInput > div > div > input {{
            border: 2px solid {colors['grid_line']};
            border-radius: 5px;
            padding: 8px 12px;
        }}
        
        .stTextInput > div > div > input:focus {{
            border-color: {colors['secondary']};
            box-shadow: 0 0 0 3px {colors['secondary']}20;
        }}
        
        .stTextArea > div > div > textarea {{
            border: 2px solid {colors['grid_line']};
            border-radius: 5px;
            padding: 8px 12px;
            font-family: 'Noto Sans JP', sans-serif;
        }}
        
        .stTextArea > div > div > textarea:focus {{
            border-color: {colors['secondary']};
            box-shadow: 0 0 0 3px {colors['secondary']}20;
        }}
        
        /* セレクトボックス */
        .stSelectbox > div > div {{
            border: 2px solid {colors['grid_line']};
            border-radius: 5px;
        }}
        
        /* メトリクス */
        .metric-container {{
            background: white;
            padding: 15px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
            margin-bottom: 10px;
        }}
        
        /* 成功・エラーメッセージ */
        .stSuccess {{
            background-color: {colors['success']}20;
            color: {colors['success']};
            border-left: 4px solid {colors['success']};
            padding: 10px;
            border-radius: 5px;
        }}
        
        .stError {{
            background-color: {colors['error']}20;
            color: {colors['error']};
            border-left: 4px solid {colors['error']};
            padding: 10px;
            border-radius: 5px;
        }}
        
        .stWarning {{
            background-color: {colors['warning']}20;
            color: {colors['warning']};
            border-left: 4px solid {colors['warning']};
            padding: 10px;
            border-radius: 5px;
        }}
        
        .stInfo {{
            background-color: {colors['info']}20;
            color: {colors['info']};
            border-left: 4px solid {colors['info']};
            padding: 10px;
            border-radius: 5px;
        }}
        
        /* ページネーション */
        .pagination {{
            display: flex;
            justify-content: center;
            align-items: center;
            gap: 20px;
            margin: 20px 0;
        }}
        
        /* アニメーション */
        @keyframes slideIn {{
            from {{
                opacity: 0;
                transform: translateY(20px);
            }}
            to {{
                opacity: 1;
                transform: translateY(0);
            }}
        }}
        
        .memo-card {{
            animation: slideIn 0.5s ease-out;
        }}
        
        /* スクロールバー */
        ::-webkit-scrollbar {{
            width: 10px;
            height: 10px;
        }}
        
        ::-webkit-scrollbar-track {{
            background: {colors['background']};
        }}
        
        ::-webkit-scrollbar-thumb {{
            background: {colors['secondary']};
            border-radius: 5px;
        }}
        
        ::-webkit-scrollbar-thumb:hover {{
            background: {colors['primary']};
        }}
        
        /* レスポンシブ対応 */
        @media (max-width: 768px) {{
            .memo-card {{
                margin: 10px 0;
                padding: 15px;
            }}
            
            h1 {{
                font-size: 1.5em;
            }}
            
            h2 {{
                font-size: 1.3em;
            }}
        }}
    </style>
    """
    
    st.markdown(css, unsafe_allow_html=True)
    
    # フォントの読み込み
    st.markdown("""
    <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    """, unsafe_allow_html=True)

def get_memo_card_html(memo, show_full=False):
    """メモカードのHTML生成"""
    colors = Config.COLORS
    
    # 日付フォーマット
    created_at = memo['created_at']
    if isinstance(created_at, str):
        from datetime import datetime
        created_at = datetime.strptime(created_at, '%Y-%m-%d %H:%M:%S.%f')
    
    date_str = created_at.strftime('%Y/%m/%d %H:%M')
    
    # コンテンツの切り詰め
    content = memo['content']
    if not show_full and len(content) > Config.MAX_CONTENT_PREVIEW:
        content = content[:Config.MAX_CONTENT_PREVIEW] + '...'
    
    # タグのHTML生成
    tags_html = ''
    if memo['tags']:
        tags_html = '<div style="margin-top: 10px;">'
        for tag in memo['tags']:
            tags_html += f'<span class="tag-item">#{tag}</span>'
        tags_html += '</div>'
    
    # お気に入りアイコン
    favorite_icon = '⭐' if memo['is_favorite'] else '☆'
    
    return f"""
    <div class="memo-card">
        <h4>{memo['category']} {memo['title']}</h4>
        <div class="memo-date">{date_str}</div>
        <div class="memo-content">{content}</div>
        {tags_html}
    </div>
    """

def apply_custom_theme():
    """Streamlitのテーマ設定を適用"""
    colors = Config.COLORS
    
    # Streamlitのconfig.toml形式でテーマを設定
    theme_config = f"""
    [theme]
    base="light"
    primaryColor="{colors['primary']}"
    backgroundColor="{colors['background']}"
    secondaryBackgroundColor="{colors['secondary']}"
    textColor="{colors['text']}"
    """
    
    return theme_config