"""
文档处理器模块

采用策略模式，为不同文件类型提供独立的处理器。
每个处理器负责提取文本内容，互不影响。
"""
from abc import ABC, abstractmethod
from typing import Optional
import re


class DocumentProcessor(ABC):
    """文档处理器基类"""
    
    @abstractmethod
    def can_process(self, file_type: str) -> bool:
        """判断是否可以处理该文件类型"""
        pass
    
    @abstractmethod
    def extract_text(self, file_content: bytes, filename: str) -> str:
        """提取文档文本内容"""
        pass
    
    @abstractmethod
    def get_supported_extensions(self) -> list:
        """获取支持的文件扩展名"""
        pass


class TxtProcessor(DocumentProcessor):
    """TXT 文件处理器"""
    
    def can_process(self, file_type: str) -> bool:
        return file_type.lower() in ['txt', 'text']
    
    def extract_text(self, file_content: bytes, filename: str) -> str:
        """提取 TXT 文本内容"""
        # 尝试多种编码
        encodings = ['utf-8', 'gbk', 'gb2312', 'utf-8-sig']
        
        for encoding in encodings:
            try:
                text = file_content.decode(encoding)
                return text
            except UnicodeDecodeError:
                continue
        
        # 如果所有编码都失败，使用 utf-8 并忽略错误
        return file_content.decode('utf-8', errors='ignore')
    
    def get_supported_extensions(self) -> list:
        return ['txt', 'text']


class PdfProcessor(DocumentProcessor):
    """PDF 文件处理器"""
    
    def can_process(self, file_type: str) -> bool:
        return file_type.lower() == 'pdf'
    
    def extract_text(self, file_content: bytes, filename: str) -> str:
        """提取 PDF 文本内容"""
        try:
            from pypdf import PdfReader
            from io import BytesIO
            
            # 从字节流创建 PDF 阅读器
            pdf_file = BytesIO(file_content)
            reader = PdfReader(pdf_file)
            
            # 提取所有页面的文本
            text_parts = []
            for page_num, page in enumerate(reader.pages, 1):
                try:
                    page_text = page.extract_text()
                    if page_text.strip():
                        text_parts.append(f"--- 第 {page_num} 页 ---\n{page_text}")
                except Exception as e:
                    print(f"警告：提取第 {page_num} 页失败: {e}")
                    continue
            
            if not text_parts:
                raise ValueError("PDF 文件中未提取到任何文本内容")
            
            return "\n\n".join(text_parts)
            
        except ImportError:
            raise ImportError("请安装 pypdf 库: pip install pypdf")
        except Exception as e:
            raise ValueError(f"PDF 文件处理失败: {str(e)}")
    
    def get_supported_extensions(self) -> list:
        return ['pdf']


class WordProcessor(DocumentProcessor):
    """Word 文件处理器"""
    
    def can_process(self, file_type: str) -> bool:
        return file_type.lower() in ['docx', 'doc']
    
    def extract_text(self, file_content: bytes, filename: str) -> str:
        """提取 Word 文本内容"""
        try:
            from docx import Document
            from io import BytesIO
            
            # 从字节流创建 Word 文档对象
            doc_file = BytesIO(file_content)
            doc = Document(doc_file)
            
            # 提取所有段落的文本
            text_parts = []
            
            # 提取段落
            for para in doc.paragraphs:
                text = para.text.strip()
                if text:
                    text_parts.append(text)
            
            # 提取表格内容
            for table in doc.tables:
                table_text = self._extract_table_text(table)
                if table_text:
                    text_parts.append(f"\n[表格]\n{table_text}")
            
            if not text_parts:
                raise ValueError("Word 文件中未提取到任何文本内容")
            
            return "\n\n".join(text_parts)
            
        except ImportError:
            raise ImportError("请安装 python-docx 库: pip install python-docx")
        except Exception as e:
            raise ValueError(f"Word 文件处理失败: {str(e)}")
    
    def _extract_table_text(self, table) -> str:
        """提取表格文本"""
        rows = []
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells]
            if any(cells):  # 如果行中有非空内容
                rows.append(" | ".join(cells))
        return "\n".join(rows)
    
    def get_supported_extensions(self) -> list:
        return ['docx', 'doc']


class MarkdownProcessor(DocumentProcessor):
    """Markdown 文件处理器"""
    
    def can_process(self, file_type: str) -> bool:
        return file_type.lower() in ['md', 'markdown']
    
    def extract_text(self, file_content: bytes, filename: str) -> str:
        """提取 Markdown 文本内容"""
        try:
            # 尝试多种编码
            encodings = ['utf-8', 'gbk', 'gb2312', 'utf-8-sig']
            
            text = None
            for encoding in encodings:
                try:
                    text = file_content.decode(encoding)
                    break
                except UnicodeDecodeError:
                    continue
            
            if text is None:
                text = file_content.decode('utf-8', errors='ignore')
            
            # 保留 Markdown 格式，但可以选择转换为纯文本
            # 这里我们保留原始 Markdown，因为它本身就很可读
            return text
            
        except Exception as e:
            raise ValueError(f"Markdown 文件处理失败: {str(e)}")
    
    def get_supported_extensions(self) -> list:
        return ['md', 'markdown']


class DocumentProcessorFactory:
    """文档处理器工厂类"""
    
    def __init__(self):
        # 注册所有处理器
        self.processors = [
            TxtProcessor(),
            PdfProcessor(),
            WordProcessor(),
            MarkdownProcessor(),
        ]
    
    def get_processor(self, file_type: str) -> Optional[DocumentProcessor]:
        """根据文件类型获取对应的处理器"""
        for processor in self.processors:
            if processor.can_process(file_type):
                return processor
        return None
    
    def get_supported_types(self) -> list:
        """获取所有支持的文件类型"""
        types = []
        for processor in self.processors:
            types.extend(processor.get_supported_extensions())
        return types
    
    def is_supported(self, file_type: str) -> bool:
        """判断文件类型是否支持"""
        return self.get_processor(file_type) is not None
