"""文档处理模块：支持PPT和PDF文档解析"""
import hashlib
from pathlib import Path
from typing import List, Optional
from loguru import logger

try:
    from pptx import Presentation
except ImportError:
    logger.warning("python-pptx未安装，PPT处理功能将不可用")
    Presentation = None

try:
    import pdfplumber
except ImportError:
    logger.warning("pdfplumber未安装，PDF处理功能将不可用")
    pdfplumber = None

try:
    import fitz  # PyMuPDF
except ImportError:
    logger.warning("PyMuPDF未安装，PDF图片提取功能将不可用")
    fitz = None

from models.mapping import DocumentMetadata, PageContent
from config.settings import settings


class DocumentProcessor:
    """文档处理器"""
    
    def __init__(self):
        self.documents_dir = Path(settings.documents_dir)
        self.documents_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_document_id(self, file_path: str) -> str:
        """生成文档ID"""
        file_path_str = str(file_path)
        return hashlib.md5(file_path_str.encode()).hexdigest()
    
    def process_ppt(self, file_path: str) -> DocumentMetadata:
        """处理PPT文档"""
        if Presentation is None:
            raise ImportError("python-pptx未安装，无法处理PPT文件")
        
        file_path_obj = Path(file_path)
        if not file_path_obj.exists():
            raise FileNotFoundError(f"文件不存在: {file_path}")
        
        logger.info(f"开始处理PPT文件: {file_path}")
        
        # 生成文档ID
        doc_id = self.generate_document_id(file_path)
        
        # 读取PPT
        prs = Presentation(file_path)
        
        # 提取每页内容
        pages = []
        for idx, slide in enumerate(prs.slides, start=1):
            # 提取文本
            text_parts = []
            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text.strip():
                    text_parts.append(shape.text.strip())
            
            page_text = "\n".join(text_parts)
            
            pages.append(PageContent(
                page_number=idx,
                text=page_text
            ))
        
        logger.info(f"PPT处理完成，共{len(pages)}页")
        
        return DocumentMetadata(
            document_id=doc_id,
            document_type="ppt",
            file_path=str(file_path_obj.absolute()),
            file_name=file_path_obj.name,
            total_pages=len(pages),
            pages=pages
        )
    
    def process_pdf(self, file_path: str) -> DocumentMetadata:
        """处理PDF文档"""
        if pdfplumber is None:
            raise ImportError("pdfplumber未安装，无法处理PDF文件")
        
        file_path_obj = Path(file_path)
        if not file_path_obj.exists():
            raise FileNotFoundError(f"文件不存在: {file_path}")
        
        logger.info(f"开始处理PDF文件: {file_path}")
        
        # 生成文档ID
        doc_id = self.generate_document_id(file_path)
        
        # 提取每页内容
        pages = []
        with pdfplumber.open(file_path) as pdf:
            for idx, page in enumerate(pdf.pages, start=1):
                # 提取文本
                text = page.extract_text() or ""
                text = text.strip()
                
                pages.append(PageContent(
                    page_number=idx,
                    text=text
                ))
        
        logger.info(f"PDF处理完成，共{len(pages)}页")
        
        return DocumentMetadata(
            document_id=doc_id,
            document_type="pdf",
            file_path=str(file_path_obj.absolute()),
            file_name=file_path_obj.name,
            total_pages=len(pages),
            pages=pages
        )
    
    def process_document(self, file_path: str) -> DocumentMetadata:
        """自动识别文档类型并处理"""
        file_path_obj = Path(file_path)
        suffix = file_path_obj.suffix.lower()
        
        if suffix == ".pptx" or suffix == ".ppt":
            return self.process_ppt(file_path)
        elif suffix == ".pdf":
            return self.process_pdf(file_path)
        else:
            raise ValueError(f"不支持的文档格式: {suffix}")

