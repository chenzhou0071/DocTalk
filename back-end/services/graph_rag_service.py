"""
GraphRAG 服务

基于图结构的 RAG 检索，支持章节级别的精准查询。
适用于小说、教材等结构化文档。

功能：
1. 构建章节关系图（章节 -> 段落）
2. 支持结构化查询（如"第一章"、"第二节"）
3. 返回完整章节内容
"""
from typing import List, Dict, Optional, Set
import re
from collections import defaultdict


class ChapterNode:
    """章节节点"""
    
    def __init__(self, title: str, level: int, start_index: int):
        self.title = title  # 章节标题
        self.level = level  # 章节层级（1=卷，2=章，3=节）
        self.start_index = start_index  # 起始段落索引
        self.end_index = None  # 结束段落索引
        self.chunks: List[Dict] = []  # 该章节包含的所有文本块
        self.parent: Optional['ChapterNode'] = None  # 父章节
        self.children: List['ChapterNode'] = []  # 子章节
    
    def add_chunk(self, chunk_index: int, content: str, metadata: Dict):
        """添加文本块"""
        self.chunks.append({
            'index': chunk_index,
            'content': content,
            'metadata': metadata
        })
    
    def get_full_content(self) -> str:
        """获取完整章节内容"""
        if not self.chunks:
            return ""
        
        # 按索引排序
        sorted_chunks = sorted(self.chunks, key=lambda x: x['index'])
        
        # 组合内容
        parts = [f"【{self.title}】\n"]
        parts.extend([chunk['content'] for chunk in sorted_chunks])
        
        return '\n\n'.join(parts)
    
    def get_summary(self) -> Dict:
        """获取章节摘要信息"""
        return {
            'title': self.title,
            'level': self.level,
            'chunk_count': len(self.chunks),
            'start_index': self.start_index,
            'end_index': self.end_index,
            'children_count': len(self.children)
        }


class DocumentGraph:
    """文档图结构"""
    
    def __init__(self, document_id: str, filename: str):
        self.document_id = document_id
        self.filename = filename
        self.chapters: List[ChapterNode] = []  # 所有章节
        self.chapter_map: Dict[str, ChapterNode] = {}  # 标题 -> 章节
        self.root_chapters: List[ChapterNode] = []  # 顶层章节
    
    def add_chapter(self, title: str, level: int, start_index: int) -> ChapterNode:
        """添加章节"""
        node = ChapterNode(title, level, start_index)
        self.chapters.append(node)
        self.chapter_map[title] = node
        return node
    
    def build_hierarchy(self):
        """构建章节层级关系"""
        # 按起始索引排序
        sorted_chapters = sorted(self.chapters, key=lambda x: x.start_index)
        
        # 设置结束索引
        for i, chapter in enumerate(sorted_chapters):
            if i + 1 < len(sorted_chapters):
                chapter.end_index = sorted_chapters[i + 1].start_index - 1
            else:
                chapter.end_index = float('inf')
        
        # 构建父子关系
        for i, chapter in enumerate(sorted_chapters):
            # 找到最近的上级章节
            for j in range(i - 1, -1, -1):
                potential_parent = sorted_chapters[j]
                if potential_parent.level < chapter.level:
                    chapter.parent = potential_parent
                    potential_parent.children.append(chapter)
                    break
            
            # 如果没有父章节，则为顶层章节
            if chapter.parent is None:
                self.root_chapters.append(chapter)
    
    def get_chapter_by_title(self, title: str) -> Optional[ChapterNode]:
        """根据标题获取章节"""
        return self.chapter_map.get(title)
    
    def get_chapter_by_query(self, query: str) -> Optional[ChapterNode]:
        """根据查询获取章节（支持模糊匹配）"""
        # 精确匹配
        if query in self.chapter_map:
            return self.chapter_map[query]
        
        # 模糊匹配
        for title, chapter in self.chapter_map.items():
            if query in title or title in query:
                return chapter
        
        return None
    
    def get_all_chapters_summary(self) -> List[Dict]:
        """获取所有章节的摘要"""
        return [chapter.get_summary() for chapter in self.chapters]


class GraphRAGService:
    """GraphRAG 服务类"""
    
    def __init__(self):
        # 文档图缓存 {document_id: DocumentGraph}
        self.document_graphs: Dict[str, DocumentGraph] = {}
        
        # 章节标题模式（按优先级排序）
        self.chapter_patterns = [
            # 组合格式：第X卷 第X章（注意：可能只有一个空格）
            (r'^第([一二三四五六七八九十百千\d]+)卷\s第([一二三四五六七八九十百千\d]+)章[\s:：]+(.*)$', 2),
            # 组合格式：第X卷 序章
            (r'^第([一二三四五六七八九十百千\d]+)卷\s序章[\s:：]+(.*)$', 2),
            # 单独的卷
            (r'^第([一二三四五六七八九十百千\d]+)卷[\s:：]+(.*)$', 1),  # 第X卷
            (r'^第([一二三四五六七八九十百千\d]+)部[\s:：]+(.*)$', 1),  # 第X部
            # 单独的章
            (r'^第([一二三四五六七八九十百千\d]+)章[\s:：]+(.*)$', 2),  # 第X章
            (r'^第([一二三四五六七八九十百千\d]+)节[\s:：]+(.*)$', 3),  # 第X节
            # 特殊章节
            (r'^序章[\s:：]+(.*)$', 2),  # 序章
            (r'^序言[\s:：]+(.*)$', 2),  # 序言
            (r'^前言[\s:：]+(.*)$', 2),  # 前言
            (r'^楔子[\s:：]+(.*)$', 2),  # 楔子
            (r'^后记[\s:：]*(.*)$', 2),  # 后记
            (r'^尾声[\s:：]+(.*)$', 2),  # 尾声
            (r'^终章[\s:：]+(.*)$', 2),  # 终章
            (r'^番外[\s:：]+(.*)$', 2),  # 番外
        ]
    
    def detect_chapter_title(self, text: str) -> Optional[tuple]:
        """
        检测是否为章节标题
        
        Returns:
            (标题, 层级) 或 None
        """
        text = text.strip()
        
        # 跳过过长的文本（章节标题通常较短）
        if len(text) > 100:
            return None
        
        for pattern, level in self.chapter_patterns:
            match = re.match(pattern, text)
            if match:
                return (text, level)
        
        return None
    
    def build_document_graph(
        self,
        document_id: str,
        filename: str,
        chunks: List[Dict]
    ) -> DocumentGraph:
        """
        构建文档图
        
        Args:
            document_id: 文档 ID
            filename: 文件名
            chunks: 文本块列表 [{'index': int, 'content': str, 'metadata': dict}]
        
        Returns:
            DocumentGraph
        """
        graph = DocumentGraph(document_id, filename)
        
        # 第一遍：检测所有章节标题
        current_chapter = None
        
        for chunk in chunks:
            chunk_index = chunk['index']
            content = chunk['content']
            metadata = chunk['metadata']
            
            # 检测是否为章节标题
            chapter_info = self.detect_chapter_title(content)
            
            if chapter_info:
                title, level = chapter_info
                # 创建新章节
                current_chapter = graph.add_chapter(title, level, chunk_index)
                # 章节标题本身也作为第一个块
                current_chapter.add_chunk(chunk_index, content, metadata)
            elif current_chapter:
                # 添加到当前章节
                current_chapter.add_chunk(chunk_index, content, metadata)
            else:
                # 没有章节，创建一个默认章节
                if not graph.chapters:
                    current_chapter = graph.add_chapter("未分类", 2, 0)
                current_chapter.add_chunk(chunk_index, content, metadata)
        
        # 构建层级关系
        graph.build_hierarchy()
        
        # 缓存图结构
        self.document_graphs[document_id] = graph
        
        print(f"✅ 构建文档图完成: {filename}")
        print(f"   - 文档ID: {document_id}")
        print(f"   - 章节数: {len(graph.chapters)}")
        print(f"   - 顶层章节: {len(graph.root_chapters)}")
        
        return graph
    
    def get_document_graph(self, document_id: str) -> Optional[DocumentGraph]:
        """获取文档图"""
        return self.document_graphs.get(document_id)
    
    def query_chapter(
        self,
        document_id: str,
        query: str
    ) -> Optional[Dict]:
        """
        查询章节内容
        
        Args:
            document_id: 文档 ID
            query: 查询（如"第一章"、"序章"）
        
        Returns:
            {
                'title': 章节标题,
                'content': 完整内容,
                'summary': 章节摘要,
                'children': 子章节列表
            }
        """
        graph = self.get_document_graph(document_id)
        if not graph:
            return None
        
        # 查找章节
        chapter = graph.get_chapter_by_query(query)
        if not chapter:
            return None
        
        return {
            'title': chapter.title,
            'content': chapter.get_full_content(),
            'summary': chapter.get_summary(),
            'children': [child.get_summary() for child in chapter.children]
        }
    
    def search_with_structure(
        self,
        document_id: str,
        query: str
    ) -> Optional[str]:
        """
        结构化搜索（优先匹配章节，然后返回完整内容）
        
        Args:
            document_id: 文档 ID
            query: 查询文本
        
        Returns:
            格式化的章节内容或章节列表
        """
        # 检测查询是否包含章节关键词
        chapter_keywords = ['章', '节', '卷', '部', '序', '后记', '尾声', '番外']
        is_chapter_query = any(keyword in query for keyword in chapter_keywords)
        
        if not is_chapter_query:
            return None
        
        # 检测是否是"列出章节"类型的查询
        list_keywords = ['所有', '全部', '有哪些', '列出', '目录', '章节名', '名字', '标题']
        is_list_query = any(keyword in query for keyword in list_keywords)
        
        if is_list_query:
            # 返回章节列表
            return self._format_chapter_list(document_id)
        
        # 提取章节标识
        chapter_query = self._extract_chapter_from_query(query)
        if not chapter_query:
            return None
        
        # 查询章节
        result = self.query_chapter(document_id, chapter_query)
        if not result:
            return None
        
        # 格式化返回
        parts = [
            f"【{result['title']}】",
            f"",
            result['content'],
            f"",
            f"--- 章节信息 ---",
            f"段落数: {result['summary']['chunk_count']}",
        ]
        
        if result['children']:
            parts.append(f"子章节: {len(result['children'])} 个")
        
        return '\n'.join(parts)
    
    def _format_chapter_list(self, document_id: str) -> Optional[str]:
        """
        格式化章节列表
        
        Args:
            document_id: 文档 ID
        
        Returns:
            格式化的章节列表
        """
        graph = self.get_document_graph(document_id)
        if not graph:
            return None
        
        chapters = graph.get_all_chapters_summary()
        if not chapters:
            return None
        
        parts = [
            "📚 文档章节列表",
            "",
        ]
        
        # 按起始位置排序
        sorted_chapters = sorted(chapters, key=lambda x: x['start_index'])
        
        for i, chapter in enumerate(sorted_chapters, 1):
            title = chapter['title']
            chunk_count = chapter['chunk_count']
            parts.append(f"{i}. {title} ({chunk_count} 个段落)")
        
        parts.append("")
        parts.append(f"共 {len(sorted_chapters)} 个章节")
        
        return '\n'.join(parts)
    
    def _extract_chapter_from_query(self, query: str) -> Optional[str]:
        """
        从查询中提取章节标识（增强版）
        
        Examples:
            "第一章讲什么" -> "第一章"
            "序章的内容" -> "序章"
            "第二节是什么" -> "第二节"
            "第一卷第一章" -> "第一卷 第一章"
        """
        # 匹配模式（按优先级）
        patterns = [
            # 组合格式
            r'(第[一二三四五六七八九十百千\d]+卷\s*第[一二三四五六七八九十百千\d]+章)',
            r'(第[一二三四五六七八九十百千\d]+卷\s*序章)',
            # 单独格式
            r'(第[一二三四五六七八九十百千\d]+卷)',
            r'(第[一二三四五六七八九十百千\d]+部)',
            r'(第[一二三四五六七八九十百千\d]+章)',
            r'(第[一二三四五六七八九十百千\d]+节)',
            # 特殊章节
            r'(序章|序言|前言|楔子)',
            r'(后记|尾声|终章)',
            r'(番外)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, query)
            if match:
                chapter_text = match.group(1)
                # 标准化空格（确保"第X卷第X章"变成"第X卷 第X章"）
                chapter_text = re.sub(r'(第[一二三四五六七八九十百千\d]+卷)(第[一二三四五六七八九十百千\d]+章)', r'\1 \2', chapter_text)
                chapter_text = re.sub(r'(第[一二三四五六七八九十百千\d]+卷)(序章)', r'\1 \2', chapter_text)
                return chapter_text
        
        return None
    
    def get_chapter_list(self, document_id: str) -> List[Dict]:
        """获取文档的章节列表"""
        graph = self.get_document_graph(document_id)
        if not graph:
            return []
        
        return graph.get_all_chapters_summary()
    
    def clear_cache(self, document_id: Optional[str] = None):
        """清除缓存"""
        if document_id:
            if document_id in self.document_graphs:
                del self.document_graphs[document_id]
                print(f"✅ 已清除文档 {document_id} 的图缓存")
        else:
            self.document_graphs.clear()
            print("✅ 已清除所有文档图缓存")


# 全局服务实例
graph_rag_service: Optional[GraphRAGService] = None


def init_graph_rag_service() -> GraphRAGService:
    """初始化 GraphRAG 服务"""
    global graph_rag_service
    graph_rag_service = GraphRAGService()
    return graph_rag_service


def get_graph_rag_service() -> GraphRAGService:
    """获取 GraphRAG 服务实例"""
    global graph_rag_service
    if graph_rag_service is None:
        graph_rag_service = init_graph_rag_service()
    return graph_rag_service
