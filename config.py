#!/usr/bin/env python3
"""
Configuration loader for ranking system
Load config.yaml and provide settings to ranker
"""

import yaml
from pathlib import Path
from typing import Dict, Any

class Config:
    def __init__(self, filepath: str = "config.yaml"):
        """Load configuration from YAML file"""
        path = Path(filepath)
        
        if not path.exists():
            print(f"⚠️  {filepath} not found, using defaults")
            self.data = self._defaults()
        else:
            with open(filepath, 'r') as f:
                self.data = yaml.safe_load(f) or {}
            print(f"✅ Loaded config from {filepath}")
        
        # Fallback to defaults if missing keys
        for key in self._defaults().keys():
            if key not in self.data:
                self.data[key] = self._defaults()[key]
    
    @staticmethod
    def _defaults() -> Dict[str, Any]:
        """Default config if file not found"""
        return {
            'scoring': {
                'embedding_similarity': 0.40,
                'skill_match': 0.20,
                'experience_fit': 0.15,
                'education_tier': 0.15,
                'career_trajectory': 0.10,
            },
            'behavioral': {
                'recent_active_days_high': 7,
                'recent_active_days_medium': 30,
                'recent_active_days_low': 90,
                'recent_active_days_very_low': 180,
                'response_rate_min': 0.5,
                'response_rate_max': 1.0,
                'open_to_work_penalty': 0.7,
                'notice_period_immediate': 30,
                'notice_period_short': 60,
                'notice_period_medium': 90,
                'notice_period_long': 999,
                'min_completeness': 50,
            },
            'honeypot': {
                'flags_threshold': 2,
                'github_score_threshold': 15,
            },
            'experience': {
                'optimal_min': 5,
                'optimal_max': 9,
                'junior_2_to_5': 0.8,
                'very_junior_0_to_3': 0.4,
                'experienced_10_to_15': 0.85,
                'senior_15_plus': 0.6,
            },
            'education': {
                'tier_1': 1.0,
                'tier_2': 0.85,
                'tier_3': 0.65,
                'tier_4': 0.45,
                'unknown': 0.5,
            },
            'target_skills': [
                'python', 'embeddings', 'retrieval', 'vector database',
                'qdrant', 'pinecone', 'milvus', 'weaviate', 'faiss',
                'ranking', 'ndcg', 'mrr', 'map', 'llm', 'fine-tuning',
                'pytorch', 'tensorflow', 'transformers',
            ],
            'output': {
                'submission_csv': 'submission.csv',
                'max_candidates': 100,
                'score_decimal_places': 6,
            },
            'debug': {
                'verbose': False,
                'sample_size': 0,  # 0 = full dataset
                'show_top_n': 10,
            },
        }
    
    def get(self, section: str, key: str = None, default=None):
        """Get config value safely"""
        if section not in self.data:
            return default
        
        if key is None:
            return self.data[section]
        
        return self.data[section].get(key, default)
    
    def scoring_weights(self) -> Dict[str, float]:
        """Get all scoring weights"""
        return self.data.get('scoring', self._defaults()['scoring'])
    
    def target_skills_set(self) -> set:
        """Get target skills as lowercase set"""
        skills = self.data.get('target_skills', [])
        return {s.lower() for s in skills}
    
    def print_config(self):
        """Pretty print current configuration"""
        print("\n" + "=" * 70)
        print("CURRENT CONFIGURATION")
        print("=" * 70)
        
        print("\n📊 Scoring Weights:")
        weights = self.scoring_weights()
        total = sum(weights.values())
        for key, val in weights.items():
            print(f"  {key:25s} {val:.2f} ({val/total*100:.0f}%)")
        
        print("\n🎯 Target Skills:")
        skills = self.data.get('target_skills', [])
        print(f"  {len(skills)} skills: {', '.join(skills[:5])}...")
        
        print("\n⚙️  Behavioral Modifiers:")
        behav = self.data.get('behavioral', {})
        print(f"  Recent active: ≤{behav.get('recent_active_days_high')} days = 1.0x")
        print(f"  Open to work penalty: {behav.get('open_to_work_penalty')}x")
        print(f"  Notice period immediate: ≤{behav.get('notice_period_immediate')} days")
        
        print("\n🚫 Honeypot Detection:")
        honeypot = self.data.get('honeypot', {})
        print(f"  Flags threshold: {honeypot.get('flags_threshold')} flags = honeypot")
        print(f"  GitHub score threshold: {honeypot.get('github_score_threshold')}")
        
        print("\n" + "=" * 70 + "\n")

if __name__ == "__main__":
    config = Config("config.yaml")
    config.print_config()
