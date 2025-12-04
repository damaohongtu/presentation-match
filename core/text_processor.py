"""文本处理模块：处理录音文本"""
import hashlib
import re
from pathlib import Path
from typing import List, Optional
from loguru import logger

from models.mapping import TranscriptMetadata, TranscriptSegment
from config.settings import settings


class TextProcessor:
    """文本处理器"""
    
    def __init__(self):
        self.transcripts_dir = Path(settings.transcripts_dir)
        self.transcripts_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_transcript_id(self, file_path: str) -> str:
        """生成录音文本ID"""
        file_path_str = str(file_path)
        return hashlib.md5(file_path_str.encode()).hexdigest()
    
    def clean_text(self, text: str) -> str:
        """清洗文本"""
        # 去除多余空白字符
        text = re.sub(r'\s+', ' ', text)
        # 去除首尾空白
        text = text.strip()
        return text
    
    def split_by_time(self, text: str) -> List[TranscriptSegment]:
        """按时间戳分段（如果文本包含时间戳）"""
        # 匹配常见的时间戳格式：00:00:00 或 [00:00:00]
        time_pattern = r'\[?(\d{1,2}):(\d{2}):(\d{2})\]?'
        segments = []
        
        lines = text.split('\n')
        current_segment = []
        current_start_time = None
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # 检查是否是时间戳行
            time_match = re.match(time_pattern, line)
            if time_match:
                # 如果有之前的片段，保存它
                if current_segment:
                    segment_text = self.clean_text('\n'.join(current_segment))
                    if segment_text:
                        segments.append(TranscriptSegment(
                            segment_index=len(segments),
                            text=segment_text,
                            start_time=current_start_time
                        ))
                    current_segment = []
                
                # 解析时间戳
                hours, minutes, seconds = map(int, time_match.groups())
                current_start_time = hours * 3600 + minutes * 60 + seconds
            else:
                current_segment.append(line)
        
        # 保存最后一个片段
        if current_segment:
            segment_text = self.clean_text('\n'.join(current_segment))
            if segment_text:
                segments.append(TranscriptSegment(
                    segment_index=len(segments),
                    text=segment_text,
                    start_time=current_start_time
                ))
        
        return segments if segments else [TranscriptSegment(
            segment_index=0,
            text=self.clean_text(text)
        )]
    
    def split_by_sentence(self, text: str, max_length: int = 500) -> List[TranscriptSegment]:
        """按句子分段"""
        # 清洗文本
        text = self.clean_text(text)
        
        # 按句号、问号、感叹号分割
        sentences = re.split(r'[。！？.!?]', text)
        segments = []
        current_segment = []
        current_length = 0
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            
            sentence_length = len(sentence)
            
            # 如果当前片段加上新句子超过最大长度，保存当前片段
            if current_length + sentence_length > max_length and current_segment:
                segment_text = ' '.join(current_segment)
                segments.append(TranscriptSegment(
                    segment_index=len(segments),
                    text=segment_text
                ))
                current_segment = []
                current_length = 0
            
            current_segment.append(sentence)
            current_length += sentence_length
        
        # 保存最后一个片段
        if current_segment:
            segment_text = ' '.join(current_segment)
            segments.append(TranscriptSegment(
                segment_index=len(segments),
                text=segment_text
            ))
        
        return segments if segments else [TranscriptSegment(
            segment_index=0,
            text=text
        )]
    
    def process_transcript(self, file_path: str, split_method: str = "auto") -> TranscriptMetadata:
        """处理录音文本文件"""
        file_path_obj = Path(file_path)
        if not file_path_obj.exists():
            raise FileNotFoundError(f"文件不存在: {file_path}")
        
        logger.info(f"开始处理录音文本文件: {file_path}")
        
        # 读取文件
        try:
            text = file_path_obj.read_text(encoding='utf-8')
        except UnicodeDecodeError:
            # 尝试其他编码
            text = file_path_obj.read_text(encoding='gbk')
        
        # 生成文档ID
        transcript_id = self.generate_transcript_id(file_path)
        
        # 分段处理
        if split_method == "auto":
            # 先尝试按时间戳分段
            segments = self.split_by_time(text)
            # 如果没有时间戳，按句子分段
            if len(segments) == 1 and not segments[0].start_time:
                segments = self.split_by_sentence(text)
        elif split_method == "time":
            segments = self.split_by_time(text)
        elif split_method == "sentence":
            segments = self.split_by_sentence(text)
        else:
            raise ValueError(f"不支持的分段方法: {split_method}")
        
        logger.info(f"录音文本处理完成，共{len(segments)}个片段")
        
        return TranscriptMetadata(
            transcript_id=transcript_id,
            file_path=str(file_path_obj.absolute()),
            file_name=file_path_obj.name,
            segments=segments
        )

