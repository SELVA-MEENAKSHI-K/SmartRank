#!/usr/bin/env python3
"""
Loader for candidates.jsonl or candidates.jsonl.gz
"""

import gzip
import json
from pathlib import Path
from typing import List, Dict, Any

def load_candidates(filepath: str, limit: int = None) -> List[Dict[str, Any]]:
    """Load candidates from JSONL or JSONL.GZ file."""
    candidates = []
    
    print(f"📂 Loading candidates from {filepath}...")
    
    if filepath.endswith('.gz'):
        with gzip.open(filepath, 'rt', encoding='utf-8') as f:
            for i, line in enumerate(f):
                if limit and i >= limit:
                    break
                if line.strip():
                    try:
                        cand = json.loads(line)
                        candidates.append(cand)
                    except json.JSONDecodeError:
                        pass
    else:
        with open(filepath, 'r', encoding='utf-8') as f:
            for i, line in enumerate(f):
                if limit and i >= limit:
                    break
                if line.strip():
                    try:
                        cand = json.loads(line)
                        candidates.append(cand)
                    except json.JSONDecodeError:
                        pass
    
    print(f"✅ Loaded {len(candidates)} candidates")
    return candidates

def load_jd(filepath: str) -> str:
    """Load job description from .docx or .txt"""
    if filepath.endswith('.docx'):
        try:
            from docx import Document
            doc = Document(filepath)
            return '\n'.join([p.text for p in doc.paragraphs if p.text.strip()])
        except:
            print("⚠️ python-docx not installed, using placeholder JD")
            return JD_PLACEHOLDER
    else:
        with open(filepath, 'r') as f:
            return f.read()

# Default JD if file not available
JD_PLACEHOLDER = """
Senior AI Engineer — Founding Team

We're looking for a Senior AI Engineer with:
- Production experience with embeddings-based retrieval systems
- Vector database experience (Pinecone, Qdrant, Milvus, Weaviate, FAISS)
- Strong Python skills
- Experience designing evaluation frameworks for ranking systems (NDCG, MRR, MAP)
- 5-9 years of experience

Nice to have:
- LLM fine-tuning experience (LoRA, QLoRA, PEFT)
- Learning-to-rank models (XGBoost-based or neural)

Red flags:
- Pure research only (no production)
- Only recent LLM experience (last 12 months)
- Haven't written production code in 18+ months
"""
