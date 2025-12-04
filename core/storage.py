"""数据持久化模块：使用SQLite存储映射关系"""
import sqlite3
import json
from pathlib import Path
from typing import List, Optional
from datetime import datetime
from loguru import logger

from models.mapping import (
    DocumentMetadata,
    TranscriptMetadata,
    MappingRelation,
    PageContent
)
from config.settings import settings


class Storage:
    """数据存储管理器"""
    
    def __init__(self):
        self.db_path = Path(settings.database_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.init_database()
    
    def get_connection(self):
        """获取数据库连接"""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        """初始化数据库表"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # 文档表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                document_id TEXT PRIMARY KEY,
                document_type TEXT NOT NULL,
                file_path TEXT NOT NULL,
                file_name TEXT NOT NULL,
                total_pages INTEGER NOT NULL,
                pages_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        
        # 录音文本表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS transcripts (
                transcript_id TEXT PRIMARY KEY,
                file_path TEXT NOT NULL,
                file_name TEXT NOT NULL,
                segments_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        
        # 映射关系表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS mappings (
                mapping_id TEXT PRIMARY KEY,
                transcript_id TEXT NOT NULL,
                document_id TEXT NOT NULL,
                segment_index INTEGER NOT NULL,
                page_number INTEGER NOT NULL,
                confidence REAL NOT NULL,
                segment_text TEXT NOT NULL,
                page_text TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT,
                FOREIGN KEY (transcript_id) REFERENCES transcripts(transcript_id),
                FOREIGN KEY (document_id) REFERENCES documents(document_id)
            )
        """)
        
        # 创建索引
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_mappings_transcript 
            ON mappings(transcript_id)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_mappings_document 
            ON mappings(document_id)
        """)
        
        conn.commit()
        conn.close()
        logger.info("数据库初始化完成")
    
    def save_document(self, document: DocumentMetadata) -> bool:
        """保存文档元数据"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            pages_json = json.dumps([page.model_dump() for page in document.pages], ensure_ascii=False)
            
            cursor.execute("""
                INSERT OR REPLACE INTO documents 
                (document_id, document_type, file_path, file_name, total_pages, pages_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                document.document_id,
                document.document_type,
                document.file_path,
                document.file_name,
                document.total_pages,
                pages_json,
                document.created_at.isoformat()
            ))
            
            conn.commit()
            conn.close()
            logger.info(f"文档已保存: {document.document_id}")
            return True
        except Exception as e:
            logger.error(f"保存文档失败: {e}")
            return False
    
    def get_document(self, document_id: str) -> Optional[DocumentMetadata]:
        """获取文档元数据"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM documents WHERE document_id = ?", (document_id,))
            row = cursor.fetchone()
            conn.close()
            
            if row:
                pages_data = json.loads(row["pages_json"])
                pages = [PageContent(**page) for page in pages_data]
                
                return DocumentMetadata(
                    document_id=row["document_id"],
                    document_type=row["document_type"],
                    file_path=row["file_path"],
                    file_name=row["file_name"],
                    total_pages=row["total_pages"],
                    pages=pages,
                    created_at=datetime.fromisoformat(row["created_at"])
                )
            return None
        except Exception as e:
            logger.error(f"获取文档失败: {e}")
            return None
    
    def save_transcript(self, transcript: TranscriptMetadata) -> bool:
        """保存录音文本元数据"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            segments_json = json.dumps(
                [segment.model_dump() for segment in transcript.segments],
                ensure_ascii=False
            )
            
            cursor.execute("""
                INSERT OR REPLACE INTO transcripts 
                (transcript_id, file_path, file_name, segments_json, created_at)
                VALUES (?, ?, ?, ?, ?)
            """, (
                transcript.transcript_id,
                transcript.file_path,
                transcript.file_name,
                segments_json,
                transcript.created_at.isoformat()
            ))
            
            conn.commit()
            conn.close()
            logger.info(f"录音文本已保存: {transcript.transcript_id}")
            return True
        except Exception as e:
            logger.error(f"保存录音文本失败: {e}")
            return False
    
    def get_transcript(self, transcript_id: str) -> Optional[TranscriptMetadata]:
        """获取录音文本元数据"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM transcripts WHERE transcript_id = ?", (transcript_id,))
            row = cursor.fetchone()
            conn.close()
            
            if row:
                from models.mapping import TranscriptSegment
                segments_data = json.loads(row["segments_json"])
                segments = [TranscriptSegment(**seg) for seg in segments_data]
                
                return TranscriptMetadata(
                    transcript_id=row["transcript_id"],
                    file_path=row["file_path"],
                    file_name=row["file_name"],
                    segments=segments,
                    created_at=datetime.fromisoformat(row["created_at"])
                )
            return None
        except Exception as e:
            logger.error(f"获取录音文本失败: {e}")
            return None
    
    def save_mappings(self, mappings: List[MappingRelation]) -> bool:
        """保存映射关系"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            import uuid
            for mapping in mappings:
                mapping_id = str(uuid.uuid4())
                cursor.execute("""
                    INSERT OR REPLACE INTO mappings 
                    (mapping_id, transcript_id, document_id, segment_index, page_number,
                     confidence, segment_text, page_text, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    mapping_id,
                    mapping.transcript_id,
                    mapping.document_id,
                    mapping.segment_index,
                    mapping.page_number,
                    mapping.confidence,
                    mapping.segment_text,
                    mapping.page_text,
                    mapping.created_at.isoformat(),
                    mapping.updated_at.isoformat() if mapping.updated_at else None
                ))
            
            conn.commit()
            conn.close()
            logger.info(f"已保存{len(mappings)}个映射关系")
            return True
        except Exception as e:
            logger.error(f"保存映射关系失败: {e}")
            return False
    
    def get_mappings(
        self,
        transcript_id: Optional[str] = None,
        document_id: Optional[str] = None
    ) -> List[MappingRelation]:
        """获取映射关系"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            if transcript_id and document_id:
                cursor.execute("""
                    SELECT * FROM mappings 
                    WHERE transcript_id = ? AND document_id = ?
                    ORDER BY segment_index
                """, (transcript_id, document_id))
            elif transcript_id:
                cursor.execute("""
                    SELECT * FROM mappings 
                    WHERE transcript_id = ?
                    ORDER BY segment_index
                """, (transcript_id,))
            elif document_id:
                cursor.execute("""
                    SELECT * FROM mappings 
                    WHERE document_id = ?
                    ORDER BY segment_index
                """, (document_id,))
            else:
                cursor.execute("SELECT * FROM mappings ORDER BY segment_index")
            
            rows = cursor.fetchall()
            conn.close()
            
            mappings = []
            for row in rows:
                mapping = MappingRelation(
                    mapping_id=row["mapping_id"],
                    transcript_id=row["transcript_id"],
                    document_id=row["document_id"],
                    segment_index=row["segment_index"],
                    page_number=row["page_number"],
                    confidence=row["confidence"],
                    segment_text=row["segment_text"],
                    page_text=row["page_text"],
                    created_at=datetime.fromisoformat(row["created_at"]),
                    updated_at=datetime.fromisoformat(row["updated_at"]) if row["updated_at"] else None
                )
                mappings.append(mapping)
            
            return mappings
        except Exception as e:
            logger.error(f"获取映射关系失败: {e}")
            return []
    
    def update_mapping(self, mapping_id: str, page_number: int) -> bool:
        """更新映射关系的页码"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                UPDATE mappings 
                SET page_number = ?, updated_at = ?
                WHERE mapping_id = ?
            """, (page_number, datetime.now().isoformat(), mapping_id))
            
            conn.commit()
            conn.close()
            logger.info(f"映射关系已更新: {mapping_id}")
            return True
        except Exception as e:
            logger.error(f"更新映射关系失败: {e}")
            return False
    
    def delete_mapping(self, mapping_id: str) -> bool:
        """删除映射关系"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("DELETE FROM mappings WHERE mapping_id = ?", (mapping_id,))
            
            conn.commit()
            conn.close()
            logger.info(f"映射关系已删除: {mapping_id}")
            return True
        except Exception as e:
            logger.error(f"删除映射关系失败: {e}")
            return False

