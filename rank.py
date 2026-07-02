#!/usr/bin/env python3
"""
REDROB HACKATHON — Main Ranking Script

Run with:
    python rank.py --candidates data/candidates.jsonl.gz --out submission.csv

Generates top 100 ranked candidates in submission.csv format
"""

import argparse
import sys
import time
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(
        description="Rank candidates for Redrob hackathon"
    )
    parser.add_argument(
        '--candidates',
        default='data/candidates.jsonl.gz',
        help='Path to candidates.jsonl or candidates.jsonl.gz'
    )
    parser.add_argument(
        '--jd',
        default='data/job_description.docx',
        help='Path to job description'
    )
    parser.add_argument(
        '--out',
        default='submission.csv',
        help='Output CSV file'
    )
    
    args = parser.parse_args()
    
    print("\n" + "=" * 80)
    print("REDROB HACKATHON — INTELLIGENT CANDIDATE RANKING")
    print("=" * 80)
    
    # Check files exist
    candidates_path = Path(args.candidates)
    if not candidates_path.exists():
        print(f"❌ ERROR: {candidates_path} not found")
        sys.exit(1)
    
    # Import after argparse (for clean help)
    from src.loader import load_candidates, load_jd
    from src.ranking import Ranker
    
    start_time = time.time()
    
    # Step 1: Load candidates
    print(f"\n[1/4] Loading candidates...")
    candidates = load_candidates(args.candidates)
    
    if not candidates:
        print("❌ ERROR: No candidates loaded")
        sys.exit(1)
    
    # Step 2: Load JD
    print(f"\n[2/4] Loading job description...")
    jd = load_jd(args.jd)
    
    # Step 3: Rank
    print(f"\n[3/4] Ranking candidates...")
    ranker = Ranker()
    ranker.embed_jd(jd)
    ranked = ranker.rank_candidates(candidates)
    
    # Step 4: Output CSV
    print(f"\n[4/4] Writing {args.out}...")
    
    with open(args.out, 'w', encoding='utf-8') as f:
        # Header
        f.write("candidate_id,rank,score,reasoning\n")
        
        # Data rows
        for rank, item in enumerate(ranked, 1):
            cid = item['candidate_id']
            score = item['score']
            reasoning = item['reasoning']
            
            # Escape quotes in reasoning
            reasoning = reasoning.replace('"', '')
            
            f.write(f'{cid},{rank},{score:.6f},"{reasoning}"\n')
    
    # Summary
    elapsed = time.time() - start_time
    
    print("\n" + "=" * 80)
    print(f"✅ SUBMISSION GENERATED SUCCESSFULLY")
    print("=" * 80)
    print(f"📊 Summary:")
    print(f"   • Total candidates ranked: {len(candidates)}")
    print(f"   • Top 100 selected: {len(ranked)}")
    print(f"   • Output file: {args.out}")
    print(f"   • Time taken: {elapsed:.1f} seconds")
    print(f"\n🏆 Top 5:")
    print("-" * 80)
    
    for rank, item in enumerate(ranked[:5], 1):
        print(f"{rank}. {item['candidate_id']} ({item['score']:.4f})")
        print(f"   {item['reasoning']}\n")
    
    print("=" * 80)
    print("📝 Next steps:")
    print("   1. Validate: python validate_submission.py submission.csv")
    print("   2. Review top 10–20 manually (do they make sense?)")
    print("   3. Check honeypot rate in top 100")
    print("   4. Submit via hack2skill portal")
    print("=" * 80 + "\n")

if __name__ == "__main__":
    main()
