from typing import List, Dict, Any
from langchain_text_splitters import RecursiveCharacterTextSplitter
from src.config import logger

class DocumentProcessor:
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 150):
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )

    def process_document(self, doc_id: str, section_data: Dict[str, str], metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        processed_chunks = []
        
        for section_name, text in section_data.items():
            chunks = self.splitter.split_text(text)
            for idx, chunk in enumerate(chunks):
                processed_chunks.append({
                    "chunkId": f"{doc_id}-{section_name}-chunk{idx:04d}",
                    "docId": doc_id,
                    "section": section_name,
                    "chunkSeqId": idx,
                    "text": chunk,
                    **metadata
                })
                
        logger.info(f"Processed document {doc_id} into {len(processed_chunks)} chunks.")
        return processed_chunks