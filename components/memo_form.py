"""
Knowledge Keeper - メモ作成フォームコンポーネント
新規メモの作成と編集機能を提供
"""

import streamlit as st
from datetime import datetime
from config import Config
from typing import Optional, List

def render_memo_form(db, memo_id: Optional[str] = None):
    """
    メモ作成・編集フォームを描画
    
    Args:
        db: データベースインスタンス
        memo_id: 編集する場合のメモID
    """
    # 編集モードの場合、既存のメモを取得
    existing_memo = None
    if memo_id:
        existing_memo = db.get_memo_by_id(memo_id)
        if not existing_memo:
            st.error("指定されたメモが見つかりません")
            return
    
    # フォームのタイトル
    form_title = "### ✏️ メモを編集" if existing_memo else "### 📝 新規メモ作成"
    st.markdown(form_title)
    
    # テンプレート選択（新規作成時のみ）
    template_content = ""
    template_used = None
    
    if not existing_memo:
        use_template = st.checkbox("テンプレートを使用")
        
        if use_template:
            template_category = st.selectbox(
                "テンプレートを選択",
                list(Config.TEMPLATES.keys())
            )
            
            if template_category:
                template = Config.TEMPLATES[template_category]
                template_content = template['content_template']
                template_used = template_category
                
                # テンプレートプレビュー
                with st.expander("テンプレートプレビュー"):
                    st.text(template_content)
    
    # メモ入力フォーム
    with st.form("memo_form", clear_on_submit=False):
        # 基本情報
        col1, col2 = st.columns([3, 1])
        
        with col1:
            default_title = existing_memo['title'] if existing_memo else ""
            if template_used and template_used in Config.TEMPLATES:
                default_title = Config.TEMPLATES[template_used].get('title_prefix', '') + " "
            
            title = st.text_input(
                "タイトル *",
                value=default_title,
                placeholder="メモのタイトルを入力",
                max_chars=100
            )
        
        with col2:
            default_category = existing_memo['category'] if existing_memo else Config.CATEGORIES[0]
            category = st.selectbox(
                "カテゴリ",
                Config.CATEGORIES,
                index=Config.CATEGORIES.index(default_category) if default_category in Config.CATEGORIES else 0
            )
        
        # 内容入力
        default_content = existing_memo['content'] if existing_memo else template_content
        content = st.text_area(
            "内容 *",
            value=default_content,
            placeholder="メモの内容を入力...",
            height=300,
            help="Markdownフォーマットに対応しています"
        )
        
        # タグ入力
        default_tags = ', '.join(existing_memo['tags']) if existing_memo and existing_memo['tags'] else ""
        tags_input = st.text_input(
            "タグ（カンマ区切り）",
            value=default_tags,
            placeholder="例: Python, Streamlit, 開発",
            help="複数のタグはカンマで区切ってください"
        )
        
        # タグのサジェスト機能
        render_tag_suggestions(db, tags_input)
        
        # 関連メモの表示（編集時または内容入力後）
        if existing_memo or (title and content):
            render_related_memos(db, title, tags_input, memo_id)
        
        # アクションボタン
        col1, col2, col3 = st.columns([1, 1, 3])
        
        with col1:
            submitted = st.form_submit_button(
                "💾 保存" if not existing_memo else "📝 更新",
                type="primary",
                use_container_width=True
            )
        
        with col2:
            cancelled = st.form_submit_button(
                "❌ キャンセル",
                use_container_width=True
            )
        
        # フォーム送信処理
        if submitted:
            if title and content:
                # タグの処理
                tags = [tag.strip() for tag in tags_input.split(',') if tag.strip()]
                
                try:
                    if existing_memo:
                        # メモの更新
                        success = db.update_memo(
                            memo_id=memo_id,
                            title=title,
                            content=content,
                            category=category,
                            tags=tags
                        )
                        if success:
                            st.success("✅ メモを更新しました！")
                            st.session_state.show_form = False
                            st.rerun()
                        else:
                            st.error("メモの更新に失敗しました")
                    else:
                        # 新規メモの保存
                        memo_id = db.save_memo(
                            title=title,
                            content=content,
                            category=category,
                            tags=tags,
                            template_used=template_used
                        )
                        st.success(f"✅ メモを保存しました！（ID: {memo_id}）")
                        
                        # フォームをリセット
                        st.session_state.show_form = False
                        st.rerun()
                        
                except Exception as e:
                    st.error(f"エラーが発生しました: {str(e)}")
            else:
                st.error("⚠️ タイトルと内容は必須です")
        
        if cancelled:
            st.session_state.show_form = False
            st.rerun()

def render_tag_suggestions(db, current_tags: str):
    """タグのサジェスト機能"""
    stats = db.get_statistics()
    
    if stats['popular_tags']:
        # 現在入力されているタグを取得
        current_tag_list = [tag.strip().lower() for tag in current_tags.split(',') if tag.strip()]
        
        # 人気タグから未使用のものを提案
        suggestions = []
        for tag_name, _ in stats['popular_tags']:
            if tag_name.lower() not in current_tag_list:
                suggestions.append(tag_name)
        
        if suggestions[:3]:  # 上位3個まで表示
            st.caption("💡 おすすめタグ: " + ", ".join([f"#{tag}" for tag in suggestions[:3]]))

def render_related_memos(db, title: str, tags: str, current_memo_id: Optional[str] = None):
    """関連メモの表示"""
    if not title:
        return
    
    # タグベースで関連メモを検索
    tag_list = [tag.strip() for tag in tags.split(',') if tag.strip()]
    
    if tag_list:
        # タグで検索
        related_memos = None
        for tag in tag_list[:3]:  # 最初の3つのタグで検索
            memos = db.get_memos(search_tags=tag)
            if not memos.empty:
                if related_memos is None:
                    related_memos = memos
                else:
                    related_memos = related_memos.append(memos)
        
        if related_memos is not None and not related_memos.empty:
            # 重複を削除し、現在のメモを除外
            related_memos = related_memos.drop_duplicates(subset=['id'])
            if current_memo_id:
                related_memos = related_memos[related_memos['id'] != current_memo_id]
            
            # 上位3件を表示
            if len(related_memos) > 0:
                with st.expander("📚 関連するメモ"):
                    for _, memo in related_memos.head(3).iterrows():
                        st.markdown(f"**{memo['category']} {memo['title']}**")
                        st.caption(f"作成: {memo['created_at'][:10]}")
                        
                        # タグ表示
                        if memo['tags']:
                            tags_str = ' '.join([f"#{tag}" for tag in memo['tags']])
                            st.caption(tags_str)