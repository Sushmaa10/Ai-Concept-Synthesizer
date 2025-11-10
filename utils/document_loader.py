from pathlib import Path
from typing import List, Dict
import pypdf
import requests
from urllib.parse import urlparse
import arxiv
import wikipedia
import config

class DocumentLoader:
    @staticmethod
    def load_pdf(file_path: str) -> str:
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = pypdf.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                return text
        except Exception as e:
            raise Exception(f"Failed to load PDF {file_path}: {e}")
    
    @staticmethod
    def load_text_file(file_path: str) -> str:
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except Exception as e:
            raise Exception(f"Failed to load text file {file_path}: {e}")
    
    @staticmethod
    def load_from_arxiv(query: str, max_results: int = 5) -> List[Dict]:
        try:
            search = arxiv.Search(
                query=query,
                max_results=max_results,
                sort_by=arxiv.SortCriterion.Relevance
            )
            papers = []
            for result in search.results():
                papers.append({
                    'title': result.title,
                    'abstract': result.summary,
                    'authors': [author.name for author in result.authors],
                    'url': result.entry_id,
                    'published': result.published.isoformat()
                })
            return papers
        except Exception as e:
            raise Exception(f"Failed to load from arXiv: {e}")
    
    @staticmethod
    def load_from_wikipedia(topic: str) -> str:
        try:
            search_results = wikipedia.search(topic, results=1)
            if not search_results:
                return f"No Wikipedia article found for: {topic}"
            page = wikipedia.page(search_results[0])
            return page.content
        except wikipedia.exceptions.DisambiguationError as e:
            page = wikipedia.page(e.options[0])
            return page.content
        except Exception as e:
            raise Exception(f"Failed to load from Wikipedia: {e}")
    
    @staticmethod
    def chunk_text(
        text: str,
        chunk_size: int = None,
        chunk_overlap: int = None
    ) -> List[str]:
        if chunk_size is None:
            chunk_size = config.CHUNK_SIZE
        if chunk_overlap is None:
            chunk_overlap = config.CHUNK_OVERLAP
        chunks = []
        start = 0
        while start < len(text):
            end = start + chunk_size
            chunk = text[start:end]
            chunks.append(chunk.strip())
            if end >= len(text):
                break
            start = end - chunk_overlap
        return chunks
    
    @staticmethod
    def chunk_with_headings(text: str) -> List[Dict]:
        lines = text.split('\n')
        chunks = []
        current_heading = "Introduction"
        current_chunk = []
        for line in lines:
            if (len(line.strip()) < 100 and 
                (line.strip().endswith(':') or line.strip().isupper() or
                 line.strip().startswith('#'))):
                if current_chunk:
                    chunks.append({
                        'text': '\n'.join(current_chunk),
                        'heading': current_heading
                    })
                    current_chunk = []
                current_heading = line.strip().replace('#', '').strip()
            else:
                current_chunk.append(line)
        if current_chunk:
            chunks.append({
                'text': '\n'.join(current_chunk),
                'heading': current_heading
            })
        if len(chunks) == 0:
            text_chunks = DocumentLoader.chunk_text(text)
            chunks = [{'text': chunk, 'heading': 'Content'} for chunk in text_chunks]
        return chunks
