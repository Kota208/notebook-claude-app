"""
Knowledge Keeper - タイムラインコンポーネント
メモの一覧表示とページネーション機能
"""

import streamlit as st
import pandas as pd
from datetime import datetime
from config import Config
from styles import get_memo_card_html

def render_timeline(memos: pd.DataFrame, db):
    """
    タイムラインを描画
    
    Args:
        memos: 表示するメモのDataFrame
        db: データベースインスタンス
    """
    if memos.empty:
        render_empty_state()
        return
    
    # 表示オプション
    col1, col2, col3 = st.columns([1, 1, 2])
    
    with col1:
        view_mode = st.selectbox(
            "表示モード",
            ["カード", "リスト", "コンパクト"],
            label_visibility="collapsed"
        )
    
    with col2:
        sort_order = st.selectbox(
            "並び順",
            ["新しい順", "古い順", "お気に入り優先"],
            label_visibility="collapsed"
        )
    
    # ソート処理
    if sort_order == "新しい順":
        memos = memos.sort_values('created_at', ascending=False)
    elif sort_order == "古い順":
        memos = memos.sort_values('created_at', ascending=True)
    elif sort_order == "お気に入り優先":
        memos = memos.sort_values(['is_favorite', 'created_at'], ascending=[False, False])
    
    # ページネーション設定
    items_per_page = Config.ITEMS_PER_PAGE
    total_items = len(memos)
    total_pages = (total_items - 1) // items_per_page + 1
    
    # 現在のページを取得
    if 'current_page' not in st.session_state:
        st.session_state.current_page = 1
    
    # ページ範囲の確認
    if st.session_state.current_page > total_pages:
        st.session_state.current_page = total_pages
    if st.session_state.current_page < 1:
        st.session_state.current_page = 1
    
    # ページネーションコントロール
    render_pagination_controls(total_pages)
    
    # 現在のページのメモを取得
    start_idx = (st.session_state.current_page - 1) * items_per_page
    end_idx = min(start_idx + items_per_page, total_items)
    page_memos = memos.iloc[start_idx:end_idx]
    
    # メモの表示
    if view_mode == "カード":
        render_card_view(page_memos, db)
    elif view_mode == "リスト":
        render_list_view(page_memos, db)
    else:  # コンパクト
        render_compact_view(page_memos, db)
    
    # 下部のページネーション
    render_pagination_controls(total_pages)
    
    # エクスポートボタン
    render_export_options(memos)

def render_empty_state():
    """空状態の表示"""
    st.info("📝 メモがまだありません。「新規メモ作成」ボタンから始めましょう！")
    
    # サンプルメモの提案
    st.markdown("### 💡 最初のメモのアイデア")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        **📚 今日読んだ本**
        - タイトルと著者
        - 印象的だった言葉
        - 実践したいこと
        """)
    
    with col2:
        st.markdown("""
        **💡 アイデアメモ**
        - 思いついたアイデア
        - なぜ良いと思ったか
        - 次のステップ
        """)
    
    with col3:
        st.markdown("""
        **📝 学習記録**
        - 今日学んだこと
        - 理解できたこと
        - 疑問点
        """)

def render_card_view(memos: pd.DataFrame, db):
    """カードビューでメモを表示"""
    for _, memo in memos.iterrows():
        with st.container():
            col1, col2 = st.columns([5, 1])
            
            with col1:
                # メモカードをHTMLで描画
                st.markdown(
                    get_memo_card_html(memo),
                    unsafe_allow_html=True
                )
            
            with col2:
                render_memo_actions(memo, db)
            
            st.markdown("")  # スペーサー

def render_list_view(memos: pd.DataFrame, db):
    """リストビューでメモを表示"""
    for _, memo in memos.iterrows():
        with st.container():
            col1, col2, col3, col4 = st.columns([3, 2, 1, 1])
            
            with col1:
                st.markdown(f"**{memo['title']}**")
                # タグ表示
                if memo['tags']:
                    tags_str = ' '.join([f"#{tag}" for tag in memo['tags']])
                    st.caption(tags_str)
            
            with col2:
                st.text(memo['category'])
                created_at = datetime.strptime(memo['created_at'], '%Y-%m-%d %H:%M:%S.%f')
                st.caption(created_at.strftime('%Y/%m/%d %H:%M'))
            
            with col3:
                # お気に入りボタン
                if st.button(
                    "⭐" if memo['is_favorite'] else "☆",
                    key=f"fav_{memo['id']}",
                    help="お気に入り"
                ):
                    db.toggle_favorite(memo['id'])
                    st.rerun()
            
            with col4:
                # アクションメニュー
                render_action_menu(memo, db)
            
            st.divider()

def render_compact_view(memos: pd.DataFrame, db):
    """コンパクトビューでメモを表示"""
    for _, memo in memos.iterrows():
        with st.container():
            # 1行表示
            created_at = datetime.strptime(memo['created_at'], '%Y-%m-%d %H:%M:%S.%f')
            date_str = created_at.strftime('%m/%d')
            
            col1, col2, col3, col4, col5 = st.columns([0.5, 2, 1, 0.5, 0.5])
            
            with col1:
                st.caption(date_str)
            
            with col2:
                st.markdown(f"**{memo['title']}**")
            
            with col3:
                if memo['tags']:
                    st.caption(f"#{memo['tags'][0]}" + (f" +{len(memo['tags'])-1}" if len(memo['tags']) > 1 else ""))
            
            with col4:
                if st.button("⭐" if memo['is_favorite'] else "☆", key=f"fav_{memo['id']}_compact"):
                    db.toggle_favorite(memo['id'])
                    st.rerun()
            
            with col5:
                if st.button("👁️", key=f"view_{memo['id']}_compact", help="詳細表示"):
                    st.session_state[f"show_detail_{memo['id']}"] = not st.session_state.get(f"show_detail_{memo['id']}", False)
            
            # 詳細表示
            if st.session_state.get(f"show_detail_{memo['id']}", False):
                with st.expander("詳細", expanded=True):
                    st.write(memo['content'])

def render_memo_actions(memo: pd.Series, db):
    """メモのアクションボタンを表示"""
    st.write("")  # スペーサー
    
    col_a, col_b, col_c = st.columns(3)
    
    with col_a:
        if st.button(
            "⭐" if memo['is_favorite'] else "☆",
            key=f"fav_{memo['id']}",
            help="お気に入り"
        ):
            db.toggle_favorite(memo['id'])
            st.rerun()
    
    with col_b:
        if st.button("✏️", key=f"edit_{memo['id']}", help="編集"):
            st.session_state[f"edit_memo_{memo['id']}"] = True
            st.rerun()
    
    with col_c:
        if st.button("🗑️", key=f"del_{memo['id']}", help="削除"):
            if st.session_state.get(f"confirm_delete_{memo['id']}", False):
                db.delete_memo(memo['id'])
                st.rerun()
            else:
                st.session_state[f"confirm_delete_{memo['id']}"] = True
                st.warning("もう一度クリックで削除")

def render_action_menu(memo: pd.Series, db):
    """アクションメニューを表示"""
    action = st.selectbox(
        "アクション",
        ["選択", "編集", "複製", "削除"],
        key=f"action_{memo['id']}",
        label_visibility="collapsed"
    )
    
    if action == "編集":
        st.session_state[f"edit_memo_{memo['id']}"] = True
        st.rerun()
    elif action == "複製":
        # メモの複製
        new_title = f"{memo['title']} (コピー)"
        db.save_memo(
            title=new_title,
            content=memo['content'],
            category=memo['category'],
            tags=memo['tags']
        )
        st.success("メモを複製しました")
        st.rerun()
    elif action == "削除":
        if st.button("削除を確認", key=f"confirm_del_{memo['id']}"):
            db.delete_memo(memo['id'])
            st.rerun()

def render_pagination_controls(total_pages: int):
    """ページネーションコントロールを表示"""
    if total_pages <= 1:
        return
    
    col1, col2, col3, col4, col5 = st.columns([1, 1, 2, 1, 1])
    
    with col1:
        if st.button("◀◀", help="最初のページ", disabled=st.session_state.current_page == 1):
            st.session_state.current_page = 1
            st.rerun()
    
    with col2:
        if st.button("◀", help="前のページ", disabled=st.session_state.current_page == 1):
            st.session_state.current_page -= 1
            st.rerun()
    
    with col3:
        # ページ番号の直接入力
        page_input = st.number_input(
            "ページ",
            min_value=1,
            max_value=total_pages,
            value=st.session_state.current_page,
            label_visibility="collapsed"
        )
        if page_input != st.session_state.current_page:
            st.session_state.current_page = page_input
            st.rerun()
        
        st.caption(f"全 {total_pages} ページ")
    
    with col4:
        if st.button("▶", help="次のページ", disabled=st.session_state.current_page == total_pages):
            st.session_state.current_page += 1
            st.rerun()
    
    with col5:
        if st.button("▶▶", help="最後のページ", disabled=st.session_state.current_page == total_pages):
            st.session_state.current_page = total_pages
            st.rerun()

def render_export_options(memos: pd.DataFrame):
    """エクスポートオプションを表示"""
    with st.expander("📤 エクスポート"):
        export_format = st.selectbox(
            "フォーマット選択",
            Config.EXPORT_FORMATS
        )
        
        if st.button("エクスポート実行", type="primary"):
            if export_format == "CSV":
                # CSVとしてダウンロード
                csv = memos.to_csv(index=False, encoding='utf-8-sig')
                st.download_button(
                    label="CSVをダウンロード",
                    data=csv,
                    file_name=f"knowledge_keeper_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
            
            elif export_format == "JSON":
                # JSONとしてダウンロード
                json_str = memos.to_json(orient='records', force_ascii=False, indent=2)
                st.download_button(
                    label="JSONをダウンロード",
                    data=json_str,
                    file_name=f"knowledge_keeper_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
            
            elif export_format == "Markdown":
                # Markdownとしてエクスポート
                markdown_content = generate_markdown_export(memos)
                st.download_button(
                    label="Markdownをダウンロード",
                    data=markdown_content,
                    file_name=f"knowledge_keeper_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                    mime="text/markdown"
                )
            
            else:
                st.info("PDF エクスポートは準備中です")

def generate_markdown_export(memos: pd.DataFrame) -> str:
    """Markdownフォーマットでエクスポートするコンテンツを生成"""
    markdown = "# Knowledge Keeper Export\n\n"
    markdown += f"エクスポート日時: {datetime.now().strftime('%Y/%m/%d %H:%M')}\n\n"
    markdown += "---\n\n"
    
    for _, memo in memos.iterrows():
        markdown += f"## {memo['title']}\n\n"
        markdown += f"- **カテゴリ**: {memo['category']}\n"
        markdown += f"- **作成日**: {memo['created_at']}\n"
        
        if memo['tags']:
            tags_str = ', '.join([f"#{tag}" for tag in memo['tags']])
            markdown += f"- **タグ**: {tags_str}\n"
        
        if memo['is_favorite']:
            markdown += "- **⭐ お気に入り**\n"
        
        markdown += f"\n{memo['content']}\n\n"
        markdown += "---\n\n"
    
    return markdown