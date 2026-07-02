#!/usr/bin/env python3
"""
Ranking Engine: Candidate scoring, embedding similarity, honeypot detection
Core logic for the hackathon submission
"""

import json
from datetime import datetime
from typing import List, Dict, Any, Tuple, Set
import numpy as np
from tqdm import tqdm

try:
    from sentence_transformers import SentenceTransformer, util
    HAS_TRANSFORMERS = True
except ImportError:
    print("⚠️  sentence-transformers not installed")
    HAS_TRANSFORMERS = False

# ============================================================================
# TEXT EXTRACTION
# ============================================================================

def extract_text_fields(candidate: Dict[str, Any]) -> str:
    """Combine all text from candidate profile for embedding"""
    text_parts = []
    
    profile = candidate.get('profile', {})
    
    # High-quality text sources
    if profile.get('headline'):
        text_parts.append(profile['headline'])
    if profile.get('summary'):
        text_parts.append(profile['summary'])
    
    # Skills (important for matching)
    skills = candidate.get('skills', [])
    if skills:
        skill_text = ' '.join([f"{s['name']} {s.get('proficiency', '')}" for s in skills])
        text_parts.append(skill_text)
    
    # Career history descriptions
    for job in candidate.get('career_history', []):
        if job.get('title'):
            text_parts.append(job['title'])
        if job.get('description'):
            text_parts.append(job['description'])
    
    # Education
    for edu in candidate.get('education', []):
        if edu.get('degree'):
            text_parts.append(edu['degree'])
        if edu.get('field_of_study'):
            text_parts.append(edu['field_of_study'])
    
    # Certifications
    for cert in candidate.get('certifications', []):
        if cert.get('name'):
            text_parts.append(cert['name'])
    
    return ' '.join(text_parts)

# ============================================================================
# HONEYPOT DETECTION
# ============================================================================

def is_honeypot(candidate: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """
    Detect fake/trap profiles using contradictory signals
    Returns: (is_fake: bool, flags: list of reasons)
    """
    flags = []
    
    profile = candidate.get('profile', {})
    skills = candidate.get('skills', [])
    education = candidate.get('education', [])
    redrob = candidate.get('redrob_signals', {})
    career = candidate.get('career_history', [])
    
    # FLAG 1: No education
    if not education:
        flags.append('no_education')
    
    # FLAG 2: No career history
    if not career:
        flags.append('no_career')
    
    # FLAG 3: All skills "expert" (obvious keyword stuffing)
    if skills and all(s.get('proficiency') == 'expert' for s in skills):
        flags.append('all_expert')
    
    # FLAG 4: Expert skills but zero endorsements (impossible)
    expert_skills = [s for s in skills if s.get('proficiency') == 'expert']
    endorsements = redrob.get('endorsements_received', 0)
    if expert_skills and endorsements == 0:
        flags.append('expert_no_endorsement')
    
    # FLAG 5: AI claims but no GitHub
    ai_keywords = {'ai', 'ml', 'machine learning', 'deep learning', 'nlp', 
                   'llm', 'retrieval', 'embedding', 'vector', 'ranking',
                   'neural', 'transformer', 'bert', 'gpt'}
    
    skill_names = ' '.join(s['name'].lower() for s in skills)
    profile_text = (profile.get('headline', '') + ' ' + profile.get('summary', '')).lower()
    full_text = skill_names + ' ' + profile_text
    
    has_ai = any(kw in full_text for kw in ai_keywords)
    github_score = redrob.get('github_activity_score', -1)
    
    if has_ai and github_score <= 15:
        flags.append('ai_no_github')
    
    # FLAG 6: Perfect profile (suspicious)
    completeness = redrob.get('profile_completeness_score', 0)
    if completeness >= 100:
        flags.append('perfect_profile')
    
    # FLAG 7: High assessments but low endorsements
    assessments = redrob.get('skill_assessment_scores', {})
    if assessments:
        high_scores = sum(1 for v in assessments.values() if v >= 85)
        if high_scores >= 4 and endorsements <= 3:
            flags.append('high_assess_low_endorse')
    
    # Decision: honeypot if 2+ flags
    is_fake = len(flags) >= 2
    
    return is_fake, flags

# ============================================================================
# SCORING FUNCTIONS
# ============================================================================

def compute_experience_fit(years: float) -> float:
    """5-9 years is sweet spot"""
    if years < 3:
        return 0.4
    elif 5 <= years <= 9:
        return 1.0
    elif 3 <= years < 5:
        return 0.8
    elif 10 <= years <= 15:
        return 0.85
    else:
        return 0.6

def compute_skill_match(candidate_skills: List[Dict], target_skills: Set[str]) -> float:
    """Fraction of target skills that candidate has"""
    if not target_skills:
        return 0.5
    
    cand_skills = {s['name'].lower() for s in candidate_skills}
    matches = cand_skills & target_skills
    
    return len(matches) / len(target_skills)

def compute_education_tier(education: List[Dict]) -> float:
    """Tier 1 > Tier 2 > Tier 3 > Tier 4"""
    if not education:
        return 0.5
    
    tier_map = {'tier_1': 1.0, 'tier_2': 0.85, 'tier_3': 0.65, 'tier_4': 0.45, 'unknown': 0.5}
    tiers = [e.get('tier', 'unknown') for e in education]
    
    return max([tier_map.get(t, 0.5) for t in tiers])

def compute_behavioral_mod(redrob: Dict) -> float:
    """Multiply score by engagement. Range: [0.4, 1.0]"""
    mod = 1.0
    
    # Recent activity (most important)
    last_active = redrob.get('last_active_date')
    if last_active:
        try:
            last_date = datetime.fromisoformat(last_active).date()
            days_ago = (datetime.now().date() - last_date).days
            
            if days_ago <= 7:
                mod *= 1.0
            elif days_ago <= 30:
                mod *= 0.9
            elif days_ago <= 90:
                mod *= 0.7
            elif days_ago <= 180:
                mod *= 0.5
            else:
                mod *= 0.3
        except:
            mod *= 0.6
    
    # Response rate to recruiters
    resp_rate = redrob.get('recruiter_response_rate', 0)
    mod *= (0.5 + resp_rate * 0.5)  # [0.5, 1.0]
    
    # Open to work
    if not redrob.get('open_to_work_flag', False):
        mod *= 0.7
    
    # Notice period
    notice = redrob.get('notice_period_days', 30)
    if notice <= 30:
        mod *= 1.0
    elif notice <= 60:
        mod *= 0.9
    elif notice <= 90:
        mod *= 0.8
    else:
        mod *= 0.6
    
    return max(0.4, min(1.0, mod))

# ============================================================================
# RANKER CLASS
# ============================================================================

class Ranker:
    def __init__(self):
        """Initialize ranker with embedding model"""
        print("🤖 Loading sentence-transformers model...")
        
        if HAS_TRANSFORMERS:
            # Use lightweight model for CPU speed (~2.5 min for 100K)
            self.model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
        else:
            self.model = None
        
        self.jd_embedding = None
        
        # Target skills for Senior AI Engineer
        self.target_skills = {
            'python', 'embeddings', 'retrieval', 'vector database',
            'qdrant', 'pinecone', 'milvus', 'weaviate', 'faiss',
            'openai', 'sentence-transformers', 'ranking',
            'ndcg', 'mrr', 'map', 'llm', 'fine-tuning', 'lora',
            'learning-to-rank', 'xgboost', 'neural networks',
            'pytorch', 'tensorflow', 'keras', 'transformers',
            'bert', 'gpt', 'rag', 'semantic search'
        }
    
    def embed_jd(self, jd_text: str):
        """Embed job description once"""
        if self.model is None:
            self.jd_embedding = None
            return
        
        print("📝 Embedding job description...")
        self.jd_embedding = self.model.encode(jd_text, convert_to_tensor=True)
    
    def score_candidate(self, candidate: Dict) -> Tuple[float, str]:
        """Compute final score for one candidate"""
        
        # Check honeypot first
        is_fake, flags = is_honeypot(candidate)
        if is_fake:
            return 0.05, f"Honeypot: {flags[0]}"
        
        # Extract features
        profile = candidate['profile']
        years = profile.get('years_of_experience', 0)
        skills = candidate.get('skills', [])
        education = candidate.get('education', [])
        redrob = candidate.get('redrob_signals', {})
        
        # Component 1: Embedding similarity
        if self.model and self.jd_embedding is not None:
            text = extract_text_fields(candidate)
            text_emb = self.model.encode(text, convert_to_tensor=True)
            sim = float(util.pytorch_cos_sim(text_emb, self.jd_embedding)[0][0])
            embedding_score = max(0, min(1, sim))
        else:
            embedding_score = 0.5  # Fallback if model not available
        
        # Component 2-5: Other factors
        skill_score = compute_skill_match(skills, self.target_skills)
        exp_score = compute_experience_fit(years)
        edu_score = compute_education_tier(education)
        
        # Simple career trajectory
        career = candidate.get('career_history', [])
        traj_score = 0.8 if len(career) >= 3 else 0.6
        
        # Composite score
        base_score = (
            0.40 * embedding_score +
            0.20 * skill_score +
            0.15 * exp_score +
            0.15 * edu_score +
            0.10 * traj_score
        )
        
        # Apply behavioral modifier
        behavioral_mod = compute_behavioral_mod(redrob)
        final_score = base_score * behavioral_mod
        final_score = min(final_score, 1.0)
        
        # Generate reasoning
        current_title = profile.get('current_title', 'Engineer')
        current_company = profile.get('current_company', 'Company')
        
        key_points = []
        
        if embedding_score > 0.7:
            key_points.append("strong JD fit")
        if skill_score > 0.6:
            key_points.append("relevant skills")
        if 5 <= years <= 9:
            key_points.append(f"{years:.1f} yrs exp")
        if behavioral_mod > 0.85:
            key_points.append("active")
        if not key_points:
            key_points.append(f"score {final_score:.2f}")
        
        reasoning = f"{current_title}; {', '.join(key_points)}"
        
        return final_score, reasoning
    
    def rank_candidates(self, candidates: List[Dict]) -> List[Dict]:
        """Rank all candidates"""
        print(f"⏱️  Ranking {len(candidates)} candidates...")
        
        ranked = []
        
        for i, cand in enumerate(tqdm(candidates)):
            if i % 10000 == 0 and i > 0:
                print(f"  {i}/{len(candidates)} done...")
            
            score, reasoning = self.score_candidate(cand)
            ranked.append({
                'candidate_id': cand['candidate_id'],
                'score': score,
                'reasoning': reasoning
            })
        
        # Sort by score descending, then by candidate_id ascending (tiebreaker)
        ranked.sort(key=lambda x: (-x['score'], x['candidate_id']))
        
        return ranked[:100]  # Top 100 only

# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    from src.loader import load_candidates, load_jd
    
    # Test on sample
    print("\n" + "=" * 70)
    print("REDROB RANKER — TESTING ON SAMPLE")
    print("=" * 70)
    
    # Load sample
    candidates = load_candidates("data/sample_candidates.json")
    
    # Load JD
    jd = load_jd("data/job_description.docx")
    
    # Rank
    ranker = Ranker()
    ranker.embed_jd(jd)
    ranked = ranker.rank_candidates(candidates)
    
    # Show top 10
    print("\n🏆 Top 10 Results:")
    print("-" * 70)
    for rank, item in enumerate(ranked[:10], 1):
        print(f"{rank:2d}. {item['candidate_id']} | Score: {item['score']:.4f}")
        print(f"    {item['reasoning']}")
    
    print("\n✅ Test complete!")
