"""匹配模块：使用DeepSeek API进行语义匹配"""
from typing import List, Tuple, Optional
from loguru import logger
from openai import OpenAI

from models.mapping import DocumentMetadata, TranscriptSegment, MappingRelation, PageContent
from config.settings import settings


class Matcher:
    """匹配器"""
    
    def __init__(self):
        self.client = OpenAI(
            api_key=settings.deepseek_api_key,
            base_url=settings.deepseek_api_base
        )
        self.model = settings.deepseek_model
        self.confidence_threshold = settings.match_confidence_threshold
    
    def create_match_prompt(self, segment_text: str, page_text: str) -> str:
        """创建匹配提示词"""
        prompt = f"""你是一个专业的文档匹配助手。请判断以下录音文本片段是否与演讲稿页面内容匹配。

录音文本片段：
{segment_text}

演讲稿页面内容：
{page_text}

请分析两者的语义相似度和相关性，然后以JSON格式返回结果：
{{
    "match": true/false,
    "confidence": 0.0-1.0之间的浮点数,
    "reason": "匹配理由"
}}

要求：
1. 如果录音文本片段与页面内容在语义上相关或相似，match为true
2. confidence表示匹配的置信度，范围0.0-1.0
3. reason简要说明匹配或不匹配的原因

只返回JSON，不要有其他内容。"""
        return prompt
    
    def match_segment_to_page(
        self,
        segment: TranscriptSegment,
        page: PageContent
    ) -> Tuple[bool, float, str]:
        """匹配单个片段到页面"""
        try:
            prompt = self.create_match_prompt(segment.text, page.text)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=500
            )
            
            result_text = response.choices[0].message.content.strip()
            
            # 解析JSON结果
            import json
            import re
            
            # 尝试提取JSON部分
            json_text = None
            if result_text.startswith("```"):
                # 提取代码块中的JSON
                json_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', result_text, re.DOTALL)
                if json_match:
                    json_text = json_match.group(1)
            elif result_text.startswith("{"):
                json_text = result_text
            
            if json_text:
                try:
                    result = json.loads(json_text)
                    match = result.get("match", False)
                    confidence = float(result.get("confidence", 0.0))
                    reason = result.get("reason", "")
                    
                    return match, confidence, reason
                except json.JSONDecodeError as e:
                    logger.warning(f"JSON解析失败: {e}, 原始文本: {json_text}")
                    return False, 0.0, f"JSON解析失败: {str(e)}"
            else:
                logger.warning(f"无法提取JSON，原始结果: {result_text}")
                return False, 0.0, "无法提取JSON结果"
        
        except Exception as e:
            logger.error(f"匹配过程出错: {e}")
            return False, 0.0, f"匹配错误: {str(e)}"
    
    def match_transcript_to_document(
        self,
        transcript_segments: List[TranscriptSegment],
        document: DocumentMetadata
    ) -> List[MappingRelation]:
        """匹配录音文本到文档"""
        logger.info(f"开始匹配，文本片段数: {len(transcript_segments)}, 文档页数: {document.total_pages}")
        
        mappings = []
        
        for segment in transcript_segments:
            best_match = None
            best_confidence = 0.0
            best_page = None
            
            # 遍历所有页面，找到最佳匹配
            for page in document.pages:
                match, confidence, reason = self.match_segment_to_page(segment, page)
                
                if match and confidence > best_confidence:
                    best_confidence = confidence
                    best_match = match
                    best_page = page
            
            # 如果找到匹配且置信度超过阈值，创建映射关系
            if best_match and best_confidence >= self.confidence_threshold and best_page:
                mapping = MappingRelation(
                    transcript_id="",  # 将在调用处设置
                    document_id=document.document_id,
                    segment_index=segment.segment_index,
                    page_number=best_page.page_number,
                    confidence=best_confidence,
                    segment_text=segment.text,
                    page_text=best_page.text
                )
                mappings.append(mapping)
                logger.info(f"片段{segment.segment_index}匹配到第{best_page.page_number}页，置信度: {best_confidence:.2f}")
            else:
                logger.warning(f"片段{segment.segment_index}未找到匹配页面（最佳置信度: {best_confidence:.2f}）")
        
        logger.info(f"匹配完成，共生成{len(mappings)}个映射关系")
        return mappings

