#!/usr/bin/env python3
"""
Loader for candidates.jsonl or candidates.jsonl.gz
Day 1 starter code
"""

import gzip
import json
from pathlib import Path
from typing import List, Dict, Any

def load_candidates(filepath: str, limit: int = None) -> List[Dict[str, Any]]:
    """
    Load candidates from JSONL or JSONL.GZ file.
    
    Args:
        filepath: Path to candidates.jsonl or candidates.jsonl.gz
        limit: Load only first N candidates (for testing)
    
    Returns:
        List of candidate dictionaries
    
    Example:
        candidates = load_candidates("data/candidates.jsonl.gz")
        print(f"Loaded {len(candidates)} candidates")
    """
    candidates = []
    path = Path(filepath)
    
    print(f"Loading candidates from {filepath}...")
    
    if filepath.endswith('.gz'):
        with gzip.open(filepath, 'rt', encoding='utf-8') as f:
            for i, line in enumerate(f):
                if limit and i >= limit:
                    break
                if line.strip():
                    try:
                        cand = json.loads(line)
                        candidates.append(cand)
                    except json.JSONDecodeError as e:
                        print(f"Warning: Line {i} invalid JSON: {e}")
    else:
        with open(filepath, 'r', encoding='utf-8') as f:
            for i, line in enumerate(f):
                if limit and i >= limit:
                    break
                if line.strip():
                    try:
                        cand = json.loads(line)
                        candidates.append(cand)
                    except json.JSONDecodeError as e:
                        print(f"Warning: Line {i} invalid JSON: {e}")
    
    print(f"Loaded {len(candidates)} candidates")
    return candidates

def validate_candidate(cand: Dict[str, Any]) -> bool:
    """
    Check if candidate has required schema fields.
    
    Returns:
        True if valid, False otherwise
    """
    required_fields = ['candidate_id', 'profile', 'career_history', 'education', 'skills', 'redrob_signals']
    return all(field in cand for field in required_fields)

def validate_candidates(candidates: List[Dict[str, Any]]) -> tuple:
    """
    Validate entire candidate list.
    
    Returns:
        (valid_count, invalid_candidates)
    """
    valid = []
    invalid = []
    
    for cand in candidates:
        if validate_candidate(cand):
            valid.append(cand)
        else:
            invalid.append(cand['candidate_id'] if 'candidate_id' in cand else 'UNKNOWN')
    
    return valid, invalid

def load_sample(filepath: str = "data/sample_candidates.json") -> List[Dict[str, Any]]:
    """
    Load sample candidates (pretty-printed JSON) for EDA.
    
    Returns:
        List of candidates
    """
    with open(filepath, 'r') as f:
        return json.load(f)

if __name__ == "__main__":
    # Quick test
    import sys
    
    # Try loading sample first
    try:
        print("=" * 70)
        print("Testing with sample_candidates.json...")
        print("=" * 70)
        samples = load_sample("data/sample_candidates.json")
        print(f"Sample loaded: {len(samples)} candidates")
        
        if samples:
            first = samples[0]
            print(f"\nFirst candidate ID: {first['candidate_id']}")
            print(f"Profile keys: {list(first['profile'].keys())}")
            print(f"Career history: {len(first['career_history'])} positions")
            print(f"Skills: {len(first['skills'])} skills")
            print(f"Redrob signals: {len(first['redrob_signals'])} signals")
    except FileNotFoundError:
        print("sample_candidates.json not found, skipping...")
    
    print("\n" + "=" * 70)
    print("Testing with full dataset (first 100)...")
    print("=" * 70)
    
    # Load full dataset (first 100)
    try:
        candidates = load_candidates("data/candidates.jsonl.gz", limit=100)
        valid, invalid = validate_candidates(candidates)
        print(f"Valid: {len(valid)}")
        print(f"Invalid: {len(invalid)}")
        
        if invalid:
            print(f"Invalid IDs: {invalid[:5]}")
    except FileNotFoundError:
        print("candidates.jsonl.gz not found")
        print("\nMake sure you have:")
        print("  - data/sample_candidates.json")
        print("  - data/candidates.jsonl.gz (or uncompressed candidates.jsonl)")
