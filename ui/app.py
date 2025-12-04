"""Streamlit主界面"""
import streamlit as st
import tempfile
import os
from pathlib import Path
from typing import Optional
from loguru import logger

from core.document_processor import DocumentProcessor
from core.text_processor import TextProcessor
from core.matcher import Matcher
from core.storage import Storage
from models.mapping import DocumentMetadata, TranscriptMetadata, MappingRelation


# 页面配置
st.set_page_config(
    page_title="录音文本与演讲稿匹配系统",
    page_icon="📄",
    layout="wide"
)

# 初始化组件
@st.cache_resource
def init_components():
    """初始化核心组件"""
    return {
        "document_processor": DocumentProcessor(),
        "text_processor": TextProcessor(),
        "matcher": Matcher(),
        "storage": Storage()
    }

components = init_components()
doc_processor = components["document_processor"]
text_processor = components["text_processor"]
matcher = components["matcher"]
storage = components["storage"]

# 会话状态初始化
if "current_document" not in st.session_state:
    st.session_state.current_document = None
if "current_transcript" not in st.session_state:
    st.session_state.current_transcript = None
if "current_mappings" not in st.session_state:
    st.session_state.current_mappings = []
if "selected_segment_index" not in st.session_state:
    st.session_state.selected_segment_index = None
if "current_page" not in st.session_state:
    st.session_state.current_page = 1


def main():
    """主函数"""
    st.title("📄 录音文本与演讲稿匹配系统")
    
    # 侧边栏：文件上传和操作
    with st.sidebar:
        st.header("📁 文件管理")
        
        # 文档上传
        st.subheader("上传演讲稿")
        uploaded_doc = st.file_uploader(
            "选择PPT或PDF文件",
            type=["pptx", "ppt", "pdf"],
            key="doc_uploader"
        )
        
        if uploaded_doc:
            if st.button("处理文档", key="process_doc"):
                with st.spinner("正在处理文档..."):
                    try:
                        # 保存临时文件
                        with tempfile.NamedTemporaryFile(
                            delete=False,
                            suffix=Path(uploaded_doc.name).suffix
                        ) as tmp_file:
                            tmp_file.write(uploaded_doc.read())
                            tmp_path = tmp_file.name
                        
                        # 处理文档
                        document = doc_processor.process_document(tmp_path)
                        storage.save_document(document)
                        st.session_state.current_document = document
                        st.success(f"文档处理完成！共{document.total_pages}页")
                        
                        # 清理临时文件
                        os.unlink(tmp_path)
                    except Exception as e:
                        st.error(f"文档处理失败: {str(e)}")
                        logger.error(f"文档处理失败: {e}")
        
        # 录音文本上传
        st.subheader("上传录音文本")
        uploaded_transcript = st.file_uploader(
            "选择文本文件",
            type=["txt", "md"],
            key="transcript_uploader"
        )
        
        if uploaded_transcript:
            if st.button("处理文本", key="process_transcript"):
                with st.spinner("正在处理文本..."):
                    try:
                        # 保存临时文件
                        with tempfile.NamedTemporaryFile(
                            delete=False,
                            suffix=Path(uploaded_transcript.name).suffix,
                            mode='w',
                            encoding='utf-8'
                        ) as tmp_file:
                            tmp_file.write(uploaded_transcript.read().decode('utf-8'))
                            tmp_path = tmp_file.name
                        
                        # 处理文本
                        transcript = text_processor.process_transcript(tmp_path)
                        storage.save_transcript(transcript)
                        st.session_state.current_transcript = transcript
                        st.success(f"文本处理完成！共{len(transcript.segments)}个片段")
                        
                        # 清理临时文件
                        os.unlink(tmp_path)
                    except Exception as e:
                        st.error(f"文本处理失败: {str(e)}")
                        logger.error(f"文本处理失败: {e}")
        
        # 匹配操作
        st.subheader("🔗 匹配操作")
        if st.session_state.current_document and st.session_state.current_transcript:
            if st.button("开始匹配", key="start_match"):
                with st.spinner("正在进行匹配，请稍候..."):
                    try:
                        mappings = matcher.match_transcript_to_document(
                            st.session_state.current_transcript.segments,
                            st.session_state.current_document
                        )
                        
                        # 设置transcript_id
                        for mapping in mappings:
                            mapping.transcript_id = st.session_state.current_transcript.transcript_id
                        
                        # 保存映射关系
                        storage.save_mappings(mappings)
                        st.session_state.current_mappings = mappings
                        st.success(f"匹配完成！共生成{len(mappings)}个映射关系")
                    except Exception as e:
                        st.error(f"匹配失败: {str(e)}")
                        logger.error(f"匹配失败: {e}")
        
        # 加载已有数据
        st.subheader("📂 加载已有数据")
        if st.button("刷新映射关系", key="refresh_mappings"):
            if st.session_state.current_document and st.session_state.current_transcript:
                mappings = storage.get_mappings(
                    transcript_id=st.session_state.current_transcript.transcript_id,
                    document_id=st.session_state.current_document.document_id
                )
                st.session_state.current_mappings = mappings
                st.success(f"已加载{len(mappings)}个映射关系")
    
    # 主内容区
    if not st.session_state.current_document or not st.session_state.current_transcript:
        st.info("👈 请在左侧栏上传演讲稿和录音文本文件")
        return
    
    # 两列布局
    col1, col2 = st.columns([0.4, 0.6])
    
    with col1:
        st.header("📝 录音文本内容")
        
        transcript = st.session_state.current_transcript
        
        # 显示文本片段
        for idx, segment in enumerate(transcript.segments):
            # 检查是否有映射关系
            has_mapping = any(
                m.segment_index == segment.segment_index 
                for m in st.session_state.current_mappings
            )
            
            # 获取映射的页码
            mapped_page = None
            if has_mapping:
                mapping = next(
                    (m for m in st.session_state.current_mappings 
                     if m.segment_index == segment.segment_index),
                    None
                )
                if mapping:
                    mapped_page = mapping.page_number
            
            # 显示片段
            with st.container():
                if mapped_page:
                    st.markdown(f"**片段 {idx + 1}** (→ 第{mapped_page}页) ✅")
                else:
                    st.markdown(f"**片段 {idx + 1}** ⚠️")
                
                # 点击事件：跳转到对应页码
                if st.button(
                    f"查看片段 {idx + 1}",
                    key=f"segment_{idx}",
                    use_container_width=True
                ):
                    if mapped_page:
                        st.session_state.current_page = mapped_page
                        st.session_state.selected_segment_index = idx
                        st.rerun()
                    else:
                        st.warning("该片段尚未匹配到页面")
                
                # 显示片段内容（截断）
                preview_text = segment.text[:200] + "..." if len(segment.text) > 200 else segment.text
                st.text_area(
                    "",
                    value=preview_text,
                    height=100,
                    key=f"text_{idx}",
                    disabled=True
                )
                st.divider()
    
    with col2:
        st.header("📄 演讲稿预览")
        
        document = st.session_state.current_document
        
        # 页码导航
        col_page1, col_page2, col_page3 = st.columns([1, 2, 1])
        with col_page1:
            if st.button("◀ 上一页", key="prev_page"):
                if st.session_state.current_page > 1:
                    st.session_state.current_page -= 1
                    st.rerun()
        with col_page2:
            st.markdown(
                f"<div style='text-align: center; padding: 10px;'>"
                f"第 {st.session_state.current_page} / {document.total_pages} 页"
                f"</div>",
                unsafe_allow_html=True
            )
        with col_page3:
            if st.button("下一页 ▶", key="next_page"):
                if st.session_state.current_page < document.total_pages:
                    st.session_state.current_page += 1
                    st.rerun()
        
        # 显示当前页面内容
        current_page_obj = next(
            (p for p in document.pages if p.page_number == st.session_state.current_page),
            None
        )
        
        if current_page_obj:
            st.subheader(f"第 {st.session_state.current_page} 页内容")
            
            # 显示页面文本
            st.text_area(
                "页面文本",
                value=current_page_obj.text,
                height=400,
                key="page_content",
                disabled=True
            )
            
            # 显示匹配的文本片段
            matched_segments = [
                m for m in st.session_state.current_mappings
                if m.page_number == st.session_state.current_page
            ]
            
            if matched_segments:
                st.subheader("匹配的文本片段")
                for mapping in matched_segments:
                    with st.expander(f"片段 {mapping.segment_index + 1} (置信度: {mapping.confidence:.2%})"):
                        st.text(mapping.segment_text)
                        st.caption(f"匹配理由: {mapping.page_text[:200]}...")
        else:
            st.warning("页面不存在")


if __name__ == "__main__":
    main()

