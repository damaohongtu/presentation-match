"""数据模型定义"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List


class PageContent(BaseModel):
    """页面内容模型"""
    page_number: int = Field(..., description="页码")
    text: str = Field(..., description="页面文本内容")
    image_path: Optional[str] = Field(None, description="页面预览图路径")


class DocumentMetadata(BaseModel):
    """文档元数据模型"""
    document_id: str = Field(..., description="文档ID")
    document_type: str = Field(..., description="文档类型：ppt或pdf")
    file_path: str = Field(..., description="文件路径")
    file_name: str = Field(..., description="文件名")
    total_pages: int = Field(..., description="总页数")
    pages: List[PageContent] = Field(default_factory=list, description="页面内容列表")
    created_at: datetime = Field(default_factory=datetime.now, description="创建时间")


class TranscriptSegment(BaseModel):
    """录音文本片段模型"""
    segment_index: int = Field(..., description="片段索引")
    text: str = Field(..., description="片段文本内容")
    start_time: Optional[float] = Field(None, description="开始时间（秒）")
    end_time: Optional[float] = Field(None, description="结束时间（秒）")


class TranscriptMetadata(BaseModel):
    """录音文本元数据模型"""
    transcript_id: str = Field(..., description="录音文本ID")
    file_path: str = Field(..., description="文件路径")
    file_name: str = Field(..., description="文件名")
    segments: List[TranscriptSegment] = Field(default_factory=list, description="文本片段列表")
    created_at: datetime = Field(default_factory=datetime.now, description="创建时间")


class MappingRelation(BaseModel):
    """映射关系模型"""
    mapping_id: Optional[str] = Field(None, description="映射ID")
    transcript_id: str = Field(..., description="录音文本ID")
    document_id: str = Field(..., description="文档ID")
    segment_index: int = Field(..., description="文本片段索引")
    page_number: int = Field(..., description="页码")
    confidence: float = Field(..., ge=0.0, le=1.0, description="置信度")
    segment_text: str = Field(..., description="文本片段内容")
    page_text: str = Field(..., description="页面文本内容")
    created_at: datetime = Field(default_factory=datetime.now, description="创建时间")
    updated_at: Optional[datetime] = Field(None, description="更新时间")

