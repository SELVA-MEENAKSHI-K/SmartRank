#!/usr/bin/env python3
"""
Feature engineering for candidate ranking
Day 4-5 starter code
"""

from datetime import datetime
from typing import List, Dict, Any, Set, Tuple

# ============================================================================
# TEXT EXTRACTION
# ============================================================================

def extract_text_fields(candidate: Dict[str, Any]) -> str:
    """
    Combine all text fields from candidate for embedding.
    
    Includes: headline, summary, skills, career descriptions, certifications
    
    Args:
        candidate: Single candidate dict
    
    Returns:
        Combined text string
    
    Example:
        text = extract_text_fields(cand)
        embedding = model.encode(text)
    """
    text_parts = []
    
    profile = candidate.get('profile', {})
    
    # Headline and summary (high-quality text)
    if profile.get('headline'):
        text_parts.append(profile['headline'])
    if profile.get('summary'):
        text_parts.append(profile['summary'])
    
    # Skills
    skills = candidate.get('skills', [])
    if skills:
        skill_names = [s['name'] for s in skills]
        text_parts.append(' '.join(skill_names))
    
    # Career history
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
# SCORING FUNCTIONS
# ============================================================================

def compute_experience_fit(years_exp: float) -> float:
    """
    Score based on years of experience.
    Senior AI Engineer sweet spot: 5-9 years
    
    Args:
        years_exp: Years of experience
    
    Returns:
        Score [0, 1]
    """
    if years_exp < 0:
        return 0.0
    elif years_exp < 3:
        return 0.4  # Junior
    elif 5 <= years_exp <= 9:
        return 1.0  # Perfect fit
    elif 3 <= years_exp < 5:
        return 0.8  # Getting there
    elif 10 <= years_exp <= 15:
        return 0.85  # Experienced
    elif years_exp > 15:
        return 0.7  # Maybe overqualified
    else:
        return 0.5

def compute_skill_match(
    candidate_skills: List[Dict[str, Any]], 
    target_skills: Set[str]
) -> float:
    """
    Score based on matching target skills.
    
    Args:
        candidate_skills: List of {'name', 'proficiency', 'endorsements', ...}
        target_skills: Set of required/desired skill names (lowercase)
    
    Returns:
        Score [0, 1] = fraction of target skills that candidate has
    
    Example:
        target = {'python', 'embeddings', 'vector database', 'llm'}
        match = compute_skill_match(cand['skills'], target)
    """
    if not target_skills:
        return 0.5
    
    candidate_skill_names = {s['name'].lower() for s in candidate_skills}
    matches = candidate_skill_names & target_skills
    
    return len(matches) / len(target_skills)

def compute_education_tier_score(education: List[Dict[str, Any]]) -> float:
    """
    Score based on institution tier.
    Tier 1 (IIT/Stanford/MIT) > Tier 2 > Tier 3 > Tier 4
    
    Args:
        education: List of {'institution', 'degree', 'tier', ...}
    
    Returns:
        Score [0, 1]
    """
    if not education:
        return 0.5  # Unknown education = neutral
    
    tier_scores = {
        'tier_1': 1.0,
        'tier_2': 0.85,
        'tier_3': 0.65,
        'tier_4': 0.45,
        'unknown': 0.5
    }
    
    tiers = [e.get('tier', 'unknown') for e in education]
    max_tier_score = max([tier_scores.get(t, 0.5) for t in tiers])
    
    return max_tier_score

def compute_career_trajectory(career_history: List[Dict[str, Any]]) -> float:
    """
    Score based on career progression (is it upward? lateral? downward?).
    
    Simple heuristic: 
    - Later roles have more responsibility = good
    - Going back to smaller companies = yellow flag
    - Staying at growing companies = good
    
    Args:
        career_history: List of {'company', 'title', 'company_size', ...}
    
    Returns:
        Score [0, 1]
    """
    if not career_history:
        return 0.5
    
    size_order = ["1-10", "11-50", "51-200", "201-500", "501-1000", "1001-5000", "5001-10000", "10001+"]
    
    # Check if moving to bigger/better companies
    trajectory_score = 0.5  # Default
    
    if len(career_history) >= 2:
        # Get company sizes (in order of appearance, which is reversed chronologically)
        sizes = [e.get('company_size', 'unknown') for e in career_history]
        
        try:
            size_indices = [size_order.index(s) if s in size_order else 3 for s in sizes]
            # Recent roles first, so check if trajectory is generally upward
            if size_indices[0] >= size_indices[-1]:  # Recent >= oldest
                trajectory_score = 0.8  # Good progression
            else:
                trajectory_score = 0.6  # Downward trajectory
        except:
            pass
    
    return trajectory_score

# ============================================================================
# BEHAVIORAL SIGNALS
# ============================================================================

def compute_behavioral_modifier(redrob_signals: Dict[str, Any]) -> float:
    """
    Compute engagement modifier (0.4–1.0).
    Active, responsive candidates > inactive candidates.
    
    Args:
        redrob_signals: All 23 behavioral signals from candidate
    
    Returns:
        Multiplier [0.4, 1.0]
    """
    mod = 1.0
    
    # 1. Recent activity (most important)
    last_active = redrob_signals.get('last_active_date')
    if last_active:
        try:
            last_active_date = datetime.fromisoformat(last_active).date()
            days_since = (datetime.now().date() - last_active_date).days
            
            if days_since <= 7:
                mod *= 1.0  # Very recent
            elif days_since <= 30:
                mod *= 0.9  # Last month
            elif days_since <= 90:
                mod *= 0.7  # Last quarter
            elif days_since <= 180:
                mod *= 0.5  # Last 6 months
            else:
                mod *= 0.3  # Inactive for 6+ months
        except:
            mod *= 0.6  # Date parsing error
    
    # 2. Recruiter response rate
    response_rate = redrob_signals.get('recruiter_response_rate', 0)
    response_mod = 0.5 + (response_rate * 0.5)  # Scale [0, 1] -> [0.5, 1.0]
    mod *= response_mod
    
    # 3. Open to work
    if not redrob_signals.get('open_to_work_flag', False):
        mod *= 0.7  # Not actively looking
    
    # 4. Profile completeness
    completeness = redrob_signals.get('profile_completeness_score', 50)
    if completeness < 50:
        mod *= 0.7
    
    # 5. Notice period (lower is better for recruiter)
    notice = redrob_signals.get('notice_period_days', 30)
    if notice <= 30:
        mod *= 1.0  # Immediate
    elif notice <= 60:
        mod *= 0.9
    elif notice <= 90:
        mod *= 0.8
    else:
        mod *= 0.6  # 90+ days to join
    
    # Ensure in valid range
    mod = max(0.4, min(1.0, mod))
    
    return mod

# ============================================================================
# HONEYPOT DETECTION
# ============================================================================

def is_honeypot(candidate: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """
    Detect fake/trap profiles using contradictory signals.
    
    Red flags:
    - No education listed
    - All skills marked "expert" (lazy keyword stuffing)
    - Expert skills but zero endorsements (impossible)
    - Claims AI/ML but no GitHub activity
    - Perfect profile (real humans have gaps)
    - No career history
    - Skill assessment scores suspiciously high
    
    Returns:
        (is_fake: bool, flags: list of reasons)
    
    Example:
        is_fake, flags = is_honeypot(cand)
        if is_fake:
            return 0.0  # Auto-reject
    """
    flags = []
    
    profile = candidate.get('profile', {})
    skills = candidate.get('skills', [])
    education = candidate.get('education', [])
    redrob = candidate.get('redrob_signals', {})
    career = candidate.get('career_history', [])
    
    # FLAG 1: No education
    if not education or len(education) == 0:
        flags.append('no_education')
    
    # FLAG 2: No career history
    if not career or len(career) == 0:
        flags.append('no_career_history')
    
    # FLAG 3: All skills marked "expert" (too lazy/obvious)
    if skills:
        expert_count = sum(1 for s in skills if s.get('proficiency') == 'expert')
        if expert_count > 0 and expert_count == len(skills):
            flags.append('all_skills_expert')
    
    # FLAG 4: Expert skills but zero endorsements (impossible)
    expert_skills = [s for s in skills if s.get('proficiency') == 'expert']
    endorsements = redrob.get('endorsements_received', 0)
    if expert_skills and endorsements == 0:
        flags.append('expert_no_endorsement')
    
    # FLAG 5: Claims AI/ML but GitHub activity is low/missing
    ai_keywords = {'ai', 'ml', 'machine learning', 'deep learning', 'nlp', 
                   'llm', 'retrieval', 'embedding', 'vector', 'ranking'}
    
    skill_text = ' '.join(s['name'].lower() for s in skills)
    profile_text = (profile.get('headline', '') + ' ' + profile.get('summary', '')).lower()
    has_ai_claim = any(kw in skill_text or kw in profile_text for kw in ai_keywords)
    
    github_score = redrob.get('github_activity_score', -1)
    if has_ai_claim and github_score <= 10:
        flags.append('ai_claim_no_github')
    
    # FLAG 6: Perfect profile (100% complete) is suspicious
    completeness = redrob.get('profile_completeness_score', 0)
    if completeness >= 100:
        flags.append('perfect_profile_completeness')
    
    # FLAG 7: High skill assessment scores but low endorsements
    skill_assessments = redrob.get('skill_assessment_scores', {})
    if skill_assessments:
        high_scores = sum(1 for v in skill_assessments.values() if v >= 80)
        if high_scores >= 5 and endorsements <= 5:
            flags.append('high_assessments_low_endorsement')
    
    # FLAG 8: Notice period > 120 days is suspicious for someone looking
    notice = redrob.get('notice_period_days', 0)
    open_to_work = redrob.get('open_to_work_flag', False)
    if open_to_work and notice > 120:
        flags.append('unlikely_notice_period')
    
    # Decision: is_honeypot if 2+ flags
    is_fake = len(flags) >= 2
    
    return is_fake, flags

# ============================================================================
# COMBINED SCORING
# ============================================================================

def compute_candidate_score(
    candidate: Dict[str, Any],
    jd_embedding,  # From sentence-transformers
    model,  # SentenceTransformer model
    target_skills: Set[str],
    weights: Dict[str, float] = None
) -> Tuple[float, str]:
    """
    Compute final score for a candidate.
    
    Components:
    - Embedding similarity (40%)
    - Skill match (20%)
    - Experience fit (15%)
    - Education tier (15%)
    - Career trajectory (10%)
    - Behavioral modifier (0.4–1.0x)
    - Honeypot penalty (0.0–0.1 if fake)
    
    Args:
        candidate: Single candidate dict
        jd_embedding: Pre-computed embedding of job description
        model: SentenceTransformer model for encoding
        target_skills: Set of desired skill names (lowercase)
        weights: Optional custom weights (default provided)
    
    Returns:
        (final_score, reasoning_string)
    """
    if weights is None:
        weights = {
            'embedding': 0.40,
            'skills': 0.20,
            'experience': 0.15,
            'education': 0.15,
            'trajectory': 0.10
        }
    
    # Check honeypot first
    is_fake, flags = is_honeypot(candidate)
    if is_fake:
        reason = f"Honeypot detected: {', '.join(flags[:2])}"
        return 0.05, reason  # Near-zero score
    
    # Extract features
    text = extract_text_fields(candidate)
    profile = candidate['profile']
    years_exp = profile.get('years_of_experience', 0)
    education = candidate.get('education', [])
    skills = candidate.get('skills', [])
    redrob = candidate.get('redrob_signals', {})
    career = candidate.get('career_history', [])
    
    # Component 1: Embedding similarity
    text_embedding = model.encode(text, convert_to_tensor=True)
    from sentence_transformers import util
    sim = float(util.pytorch_cos_sim(text_embedding, jd_embedding)[0][0])
    embedding_score = max(0, sim)  # [0, 1]
    
    # Component 2: Skill match
    skill_score = compute_skill_match(skills, target_skills)
    
    # Component 3: Experience fit
    exp_score = compute_experience_fit(years_exp)
    
    # Component 4: Education
    edu_score = compute_education_tier_score(education)
    
    # Component 5: Career trajectory
    traj_score = compute_career_trajectory(career)
    
    # Composite base score
    base_score = (
        weights['embedding'] * embedding_score +
        weights['skills'] * skill_score +
        weights['experience'] * exp_score +
        weights['education'] * edu_score +
        weights['trajectory'] * traj_score
    )
    
    # Apply behavioral modifier
    behavioral_mod = compute_behavioral_modifier(redrob)
    final_score = base_score * behavioral_mod
    
    # Cap at 1.0
    final_score = min(final_score, 1.0)
    
    # Generate reasoning
    current_title = profile.get('current_title', 'Engineer')
    current_company = profile.get('current_company', 'unknown company')
    
    key_points = []
    
    if embedding_score > 0.7:
        key_points.append(f"strong JD alignment ({embedding_score:.2f})")
    
    if skill_score > 0.6:
        key_points.append("relevant skills")
    
    if 5 <= years_exp <= 9:
        key_points.append(f"{years_exp:.1f} years experience")
    
    if behavioral_mod > 0.85:
        key_points.append("recently active")
    
    if len(key_points) == 0:
        key_points.append(f"score {final_score:.3f}")
    
    reasoning = f"{current_title} at {current_company}; {', '.join(key_points)}."
    
    return final_score, reasoning

if __name__ == "__main__":
    # Quick test with sample
    import json
    
    with open("data/sample_candidates.json") as f:
        samples = json.load(f)
    
    if samples:
        cand = samples[0]
        print("=" * 70)
        print(f"Testing features on {cand['candidate_id']}")
        print("=" * 70)
        
        # Test text extraction
        text = extract_text_fields(cand)
        print(f"\nExtracted text ({len(text)} chars):")
        print(text[:200] + "...")
        
        # Test experience fit
        exp = cand['profile'].get('years_of_experience', 0)
        exp_score = compute_experience_fit(exp)
        print(f"\nExperience: {exp} years -> score {exp_score:.2f}")
        
        # Test education
        edu = cand.get('education', [])
        edu_score = compute_education_tier_score(edu)
        print(f"Education: {len(edu)} degrees -> score {edu_score:.2f}")
        
        # Test honeypot
        is_fake, flags = is_honeypot(cand)
        print(f"\nHoneypot check: {'YES' if is_fake else 'NO'}")
        if flags:
            print(f"Flags: {flags}")
