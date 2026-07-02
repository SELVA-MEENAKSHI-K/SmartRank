# Redrob Hackathon — 23-Day Execution Plan
**Deadline: 02/07/2026 11:59 PM IST** | **Days Left: 23** | **Challenge: Intelligent Candidate Discovery & Ranking**

---

## 📊 THE PROBLEM (Quick Summary)

- **Input**: 100,000 candidate profiles (gzipped JSONL)
- **Output**: Top 100 ranked candidates for "Senior AI Engineer" role (CSV with rank, score, reasoning)
- **Goal**: Semantic ranking (NOT keyword matching) + honeypot detection
- **Constraints**: 5 min runtime, CPU-only, 16GB RAM, no network calls
- **Traps**: ~80 fake profiles designed to fool simple rankers

**Honest Truth**: This is NOT a leaderboard competition — judges will read your code and interview you. Your reasoning + code quality matter MORE than your NDCG score.

---

## 🎯 WHAT THE JOB NEEDS (From JD)

### MUST HAVE (Non-negotiable)
1. **Production embeddings + retrieval** (sentence-transformers, BGE, E5, OpenAI, etc.)
2. **Vector DB experience** (Pinecone, Qdrant, Milvus, Weaviate, FAISS)
3. **Strong Python**
4. **Ranking evaluation frameworks** (NDCG, MRR, MAP understanding)
5. **5–9 years experience** (but portfolio > resume years)

### NICE-TO-HAVE
- LLM fine-tuning (LoRA, QLoRA, PEFT)
- Learning-to-rank (XGBoost, neural LTR)
- Career progression in AI/ML
- Bangalore/Pune based (flexible)

### RED FLAGS (Auto-disqualify)
- Pure research only (no production)
- LLMs as entire career (last 12 months only)
- Haven't written production code in 18+ months

---

## 📈 YOUR RANKING STRATEGY (Architecture Overview)

```
┌─────────────────────────────────────────────────────────────────┐
│                    RANKING PIPELINE                             │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  1. LOAD & VALIDATE                                            │
│     ├─ Parse candidates.jsonl.gz                              │
│     └─ Build lookup tables (skills, experience, etc.)         │
│                                                                 │
│  2. FEATURE ENGINEERING (Per Candidate)                        │
│     ├─ JD Embedding (one-time)                                │
│     ├─ Text Fields → Summary text (profile + headline)        │
│     ├─ Skills → Combined text                                 │
│     ├─ Career history → Role descriptions                     │
│     └─ Education → Institution + tier                         │
│                                                                 │
│  3. EMBEDDING SCORING                                          │
│     ├─ Embed candidate text (sentence-transformers)           │
│     └─ Cosine similarity vs JD embedding = BASE SCORE         │
│                                                                 │
│  4. MULTI-FACTOR SCORING                                       │
│     ├─ Experience years (5-9 range is sweet spot)             │
│     ├─ Education tier (tier_1 > tier_2 > tier_3)              │
│     ├─ Skill match (Python, retrieval, vector DB, LLM)       │
│     ├─ Career trajectory (upward = good)                      │
│     └─ Behavioral signals (recency, engagement)               │
│                                                                 │
│  5. HONEYPOT DETECTION                                         │
│     ├─ Flag: No education (fake)                              │
│     ├─ Flag: Impossible skills (all "expert")                 │
│     ├─ Flag: Contradictory signals (highly skilled but 0      │
│     │        endorsements, 0 assessments)                     │
│     ├─ Flag: No GitHub activity but claims ML expert          │
│     └─ Flag: Perfect profiles (real humans have gaps)         │
│                                                                 │
│  6. BEHAVIORAL MODIFIER                                        │
│     ├─ Recent activity (last_active_date)                     │
│     ├─ Response rate (recruiter engagement)                   │
│     ├─ Profile completeness                                   │
│     └─ MULTIPLY score by engagement modifier (0.6–1.0)        │
│                                                                 │
│  7. RANK & OUTPUT                                              │
│     ├─ Sort by final_score DESC                               │
│     ├─ Select top 100                                         │
│     └─ Generate 1-2 sentence reasoning per candidate          │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📅 23-DAY BREAKDOWN

### **PHASE 1: UNDERSTANDING & DATA (Days 1-3)**

#### Day 1 (Today!) — Data Inspection & Planning
- [ ] **Read docs** (60 min):
  - job_description.docx (understand Senior AI Engineer needs)
  - redrob_signals_doc.docx (understand 23 signals + honeypots)
  - submission_spec.docx (full rules, metrics, evaluation)
  - candidate_schema.json (data structure)
  
- [ ] **Inspect sample candidates** (30 min):
  - Load sample_candidates.json
  - Understand: profile, career_history, education, skills, redrob_signals
  - Identify: what makes a GOOD candidate vs BAD/FAKE candidate
  
- [ ] **Load the full dataset** (30 min):
  - Extract candidates.jsonl.gz (465 MB uncompressed)
  - Count: should be 100,000 lines
  - Sample: inspect random 10 candidates
  
- [ ] **Create folder structure** (20 min):
  ```
  redrob-ranker/
  ├── data/
  │   ├── candidates.jsonl          # 100K candidates
  │   ├── job_description.txt       # JD (extracted)
  │   └── reference_signals.txt     # 23 signals reference
  ├── src/
  │   ├── __init__.py
  │   ├── loader.py                 # Load candidates.jsonl
  │   ├── features.py               # Feature engineering
  │   ├── ranking.py                # Ranking algorithm
  │   ├── honeypot.py               # Honeypot detection
  │   └── output.py                 # CSV generation
  ├── notebooks/
  │   └── exploration.ipynb         # EDA + debugging
  ├── rank.py                       # Main script
  ├── validate.py                   # Run validate_submission.py
  ├── submission_metadata.yaml      # Metadata
  ├── README.md
  └── requirements.txt
  ```

#### Day 2 — EDA & Quick Statistics
- [ ] **Load 100K candidates** and compute statistics:
  ```python
  - Distribution of years_of_experience
  - Top 10 skills (frequency)
  - Education tier breakdown
  - Geographic distribution
  - Redrob signal distributions (response rate, activity, etc.)
  ```
  
- [ ] **Identify GOOD candidates manually** (spot-check 20):
  - Look for: 5-9 years, embeddings/retrieval/vector DB mentioned, strong recent activity
  - Note: what makes them stand out?
  
- [ ] **Identify FAKE candidates** (spot-check 20):
  - Look for: impossible skill combinations, no education, all "expert" without endorsements
  - Note: what patterns make them obviously fake?

#### Day 3 — Feature Engineering Design
- [ ] **Design the scoring function** (on paper/whiteboard):
  ```
  final_score = 
    (0.40 × embedding_similarity) +
    (0.20 × skill_match_score) +
    (0.15 × experience_fit_score) +
    (0.15 × career_trajectory_score) +
    (0.10 × education_tier_score)
  ) × behavioral_modifier × honeypot_penalty
  ```
  
- [ ] **List honeypot signals** to detect:
  - No education listed
  - All skills marked "expert" (>50% expert = flag)
  - 0 endorsements but "expert" skills
  - 0 GitHub activity but claims AI/ML expertise
  - No career history
  - Impossible combinations (just hired but claims 8 years)
  - Perfect profile completeness (100%) + zero engagement

---

### **PHASE 2: CODE SKELETON (Days 4-6)**

#### Day 4 — Data Loading & Validation
```python
# src/loader.py
import gzip
import json

def load_candidates(filepath):
    """Load candidates.jsonl or candidates.jsonl.gz"""
    if filepath.endswith('.gz'):
        with gzip.open(filepath, 'rt') as f:
            return [json.loads(line) for line in f if line.strip()]
    else:
        with open(filepath) as f:
            return [json.loads(line) for line in f if line.strip()]

def validate_candidate(cand):
    """Check schema: required fields present"""
    required = ['candidate_id', 'profile', 'career_history', 
                'education', 'skills', 'redrob_signals']
    return all(k in cand for k in required)

if __name__ == "__main__":
    cands = load_candidates("data/candidates.jsonl.gz")
    print(f"Loaded {len(cands)} candidates")
    valid = [c for c in cands if validate_candidate(c)]
    print(f"Valid: {len(valid)}")
```

#### Day 5 — Feature Engineering Framework
```python
# src/features.py
import re
from datetime import datetime

def extract_text_fields(candidate):
    """Combine candidate's text: headline + summary + skills + career"""
    profile = candidate['profile']
    
    text_parts = [
        profile.get('headline', ''),
        profile.get('summary', ''),
    ]
    
    # Skills
    skills_text = ' '.join([s['name'] for s in candidate.get('skills', [])])
    text_parts.append(skills_text)
    
    # Career descriptions
    for job in candidate.get('career_history', []):
        text_parts.append(job.get('description', ''))
    
    return ' '.join(text_parts)

def compute_experience_fit(years_exp):
    """5-9 years is sweet spot for Senior AI Engineer"""
    if years_exp < 5:
        return 0.4  # Junior, but could be strong
    elif 5 <= years_exp <= 9:
        return 1.0  # Perfect range
    elif 10 <= years_exp <= 15:
        return 0.8  # Experienced but maybe overqualified
    else:
        return 0.5  # Either too junior or too senior

def compute_skill_match(skills, target_skills):
    """Match candidate skills against target skill set"""
    candidate_skills = {s['name'].lower() for s in skills}
    matches = candidate_skills & target_skills
    return len(matches) / max(len(target_skills), 1)

def compute_education_tier_score(education):
    """Tier 1 institutions score higher"""
    if not education:
        return 0.0
    
    tier_scores = {
        'tier_1': 1.0,
        'tier_2': 0.8,
        'tier_3': 0.6,
        'tier_4': 0.4,
        'unknown': 0.5
    }
    
    tiers = [e.get('tier', 'unknown') for e in education]
    return max([tier_scores.get(t, 0.5) for t in tiers], default=0.5)

def compute_behavioral_modifier(redrob_signals):
    """Multiply score by engagement: active candidates > inactive"""
    mod = 1.0
    
    # Recent activity
    last_active = redrob_signals.get('last_active_date')
    if last_active:
        days_since = (datetime.now().date() - datetime.fromisoformat(last_active).date()).days
        if days_since < 7:
            mod *= 1.0
        elif days_since < 30:
            mod *= 0.9
        elif days_since < 90:
            mod *= 0.7
        else:
            mod *= 0.4  # Inactive
    
    # Response rate
    response_rate = redrob_signals.get('recruiter_response_rate', 0)
    mod *= (0.5 + response_rate)  # 0.5–1.5 range
    
    # Open to work
    if not redrob_signals.get('open_to_work_flag', False):
        mod *= 0.7
    
    return mod

def is_honeypot(candidate):
    """Detect fake/trap profiles"""
    profile = candidate['profile']
    skills = candidate.get('skills', [])
    education = candidate.get('education', [])
    redrob = candidate.get('redrob_signals', {})
    
    flags = []
    
    # No education = suspicious
    if not education:
        flags.append('no_education')
    
    # All skills "expert" = likely fake
    if skills and all(s.get('proficiency') == 'expert' for s in skills):
        flags.append('all_expert')
    
    # Expert skills but no endorsements = suspicious
    expert_skills = [s for s in skills if s.get('proficiency') == 'expert']
    if expert_skills and redrob.get('endorsements_received', 0) == 0:
        flags.append('expert_no_endorsement')
    
    # Claims AI but no GitHub = suspicious
    ai_terms = ['ai', 'ml', 'machine learning', 'deep learning', 'nlp']
    skill_names = {s['name'].lower() for s in skills}
    has_ai_skill = any(term in ' '.join(skill_names) for term in ai_terms)
    if has_ai_skill and redrob.get('github_activity_score', -1) < 20:
        flags.append('ai_no_github')
    
    # 100% profile completeness is suspicious (real profiles have gaps)
    if redrob.get('profile_completeness_score', 0) >= 100:
        flags.append('perfect_profile')
    
    return len(flags) > 0, flags
```

#### Day 6 — Embeddings & Similarity
```python
# src/ranking.py
from sentence_transformers import SentenceTransformer, util
import numpy as np

class Ranker:
    def __init__(self):
        # Use lightweight model for CPU (can process 100K in ~5 min)
        self.model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
        self.jd_embedding = None
        
        # Define target skills for Senior AI Engineer
        self.target_skills = {
            'python', 'embeddings', 'retrieval', 'vector database',
            'qdrant', 'pinecone', 'milvus', 'weaviate', 'faiss',
            'openai', 'sentence-transformers', 'ranking',
            'ndcg', 'mrr', 'map', 'llm', 'fine-tuning', 'lora',
            'learning-to-rank', 'xgboost', 'neural networks'
        }
    
    def embed_jd(self, jd_text):
        """Embed the job description once"""
        self.jd_embedding = self.model.encode(jd_text, convert_to_tensor=True)
    
    def rank_candidates(self, candidates, jd_text):
        """Main ranking function"""
        self.embed_jd(jd_text)
        
        ranked = []
        for i, cand in enumerate(candidates):
            if i % 10000 == 0:
                print(f"Processing {i}/{len(candidates)}...")
            
            score, reasoning = self.score_candidate(cand)
            ranked.append({
                'candidate_id': cand['candidate_id'],
                'score': score,
                'reasoning': reasoning,
                'flags': cand.get('_flags', [])
            })
        
        # Sort by score descending
        ranked = sorted(ranked, key=lambda x: (-x['score'], x['candidate_id']))
        return ranked[:100]  # Top 100
    
    def score_candidate(self, cand):
        """Compute final score for a candidate"""
        from features import (
            extract_text_fields, compute_experience_fit,
            compute_skill_match, compute_education_tier_score,
            compute_behavioral_modifier, is_honeypot
        )
        
        # Check honeypot
        is_fake, flags = is_honeypot(cand)
        cand['_flags'] = flags
        if is_fake:
            return 0.1, f"HONEYPOT: {', '.join(flags)}"
        
        # Extract features
        text = extract_text_fields(cand)
        profile = cand['profile']
        years_exp = profile.get('years_of_experience', 0)
        education = cand.get('education', [])
        skills = cand.get('skills', [])
        redrob = cand.get('redrob_signals', {})
        
        # 1. Embedding similarity
        text_embedding = self.model.encode(text, convert_to_tensor=True)
        sim_score = float(util.pytorch_cos_sim(text_embedding, self.jd_embedding)[0][0])
        embedding_component = max(0, sim_score)  # [0, 1]
        
        # 2. Skill match
        skill_component = compute_skill_match(skills, self.target_skills)
        
        # 3. Experience fit
        experience_component = compute_experience_fit(years_exp)
        
        # 4. Education tier
        education_component = compute_education_tier_score(education)
        
        # 5. Career trajectory (simple: does current_company_size indicate growth?)
        career_trajectory = 0.7  # Default; can improve
        
        # Composite score
        base_score = (
            0.40 * embedding_component +
            0.20 * skill_component +
            0.15 * experience_component +
            0.15 * education_component +
            0.10 * career_trajectory
        )
        
        # Apply behavioral modifier
        behavioral_mod = compute_behavioral_modifier(redrob)
        final_score = base_score * behavioral_mod
        
        # Cap at 1.0
        final_score = min(final_score, 1.0)
        
        # Generate reasoning
        key_strengths = []
        if embedding_component > 0.7:
            key_strengths.append("strong JD alignment")
        if skill_component > 0.5:
            key_strengths.append("relevant skills")
        if experience_component == 1.0:
            key_strengths.append(f"{years_exp} years experience")
        if behavioral_mod > 0.8:
            key_strengths.append("recent engagement")
        
        current_role = profile.get('current_title', 'unknown')
        reasoning = f"{current_role} with {', '.join(key_strengths)}. Score: {final_score:.3f}"
        
        return final_score, reasoning
```

---

### **PHASE 3: FULL IMPLEMENTATION (Days 7-14)**

#### Day 7 — Integrate Everything & Test on Sample
- [ ] Combine loader.py + features.py + ranking.py
- [ ] Run on sample_candidates.json (50 candidates)
- [ ] Verify:
  - Scores are in [0, 1]
  - Scores non-increasing with rank
  - Top 50 make sense (spot-check 5)
  - Reasoning strings are reasonable

#### Day 8 — Full Dataset Run (50K sample)
- [ ] Load first 50K from candidates.jsonl
- [ ] Time the execution (should be ~2.5 min for 50K)
- [ ] Verify ranking quality on this sample
- [ ] Optimize if too slow

#### Day 9 — Optimize for Speed (if needed)
- [ ] Profile runtime bottlenecks
- [ ] Options:
  - Batch embeddings (encode 100 at a time vs 1)
  - Use GPU if available (optional, for local testing only)
  - Prune candidates early (honeypot filter first, then score top 10K)
  - Cache JD embedding
- [ ] Target: < 5 min for 100K on CPU

#### Day 10 — Honeypot Detection Refinement
- [ ] Re-read redrob_signals_doc.docx for detailed trap definitions
- [ ] Enhance is_honeypot() function with 5-6 more sophisticated checks
- [ ] Test on sample: should catch obvious fakes
- [ ] Ensure honeypot rate in top 100 < 10%

#### Day 11 — Behavioral Signal Tuning
- [ ] Deep dive into redrob_signals:
  - profile_completeness_score
  - github_activity_score
  - skill_assessment_scores
  - recruiter_response_rate
  - notice_period_days
  - offer_acceptance_rate
- [ ] Adjust modifier formula to heavily weight recent activity + engagement

#### Day 12 — Reasoning Generation Improvement
- [ ] Current reasoning is too generic
- [ ] Improve: Extract specific strengths per candidate
  - "Shipped vector search at scale at Company X"
  - "7+ years building RAG systems in production"
  - "Strong in Python + PyTorch + Transformers"
- [ ] Template (avoid hallucination):
  ```
  "{current_role} with {years_exp} years building {key_skillset} at {recent_company}; 
  {strength_1} and {strength_2}."
  ```

#### Day 13 — Full 100K Run & CSV Output
```python
# rank.py (main script)
import sys
from src.loader import load_candidates
from src.ranking import Ranker

def main():
    # Load candidates
    print("Loading candidates...")
    candidates = load_candidates("data/candidates.jsonl.gz")
    print(f"Loaded {len(candidates)} candidates")
    
    # Load JD
    with open("data/job_description.txt") as f:
        jd_text = f.read()
    
    # Rank
    print("Ranking candidates...")
    ranker = Ranker()
    top_100 = ranker.rank_candidates(candidates, jd_text)
    
    # Output CSV
    print("Writing submission.csv...")
    with open("submission.csv", "w") as f:
        f.write("candidate_id,rank,score,reasoning\n")
        for rank, item in enumerate(top_100, 1):
            cid = item['candidate_id']
            score = item['score']
            reasoning = item['reasoning'].replace('"', '')  # Escape quotes
            f.write(f'{cid},{rank},{score:.6f},"{reasoning}"\n')
    
    print("Done!")

if __name__ == "__main__":
    main()
```

- [ ] Run: `python rank.py`
- [ ] Output: submission.csv (100 rows + header)
- [ ] Validate: `python validate_submission.py submission.csv`

#### Day 14 — Testing & Validation
- [ ] Run validator script: should pass all checks
- [ ] Spot-check CSV:
  - Row 1: header correct
  - Rows 2-101: exactly 100 data rows
  - Ranks: 1 to 100, no duplicates
  - Scores: non-increasing with rank
  - candidate_ids: valid format, no duplicates
  - Reasoning: no empty, no hallucinations

---

### **PHASE 4: PRESENTATION & SUBMISSION (Days 15-23)**

#### Day 15 — GitHub Repository Setup
```bash
cd ~/redrob-ranker
git init
git add .
git commit -m "Initial: full ranking solution"
git remote add origin https://github.com/YOUR_USERNAME/redrob-ranker
git push origin main
```

Structure:
```
redrob-ranker/
├── README.md
│   ├── Overview (1 para)
│   ├── Architecture (diagram + explanation)
│   ├── Setup (pip install -r requirements.txt)
│   ├── Usage (python rank.py --candidates ... --out ...)
│   └── Results (link to submission)
├── requirements.txt
│   └── sentence-transformers==2.2.2
│       torch==2.0.0  (or cpu version)
│       tqdm==4.65.0
├── src/
│   ├── __init__.py
│   ├── loader.py
│   ├── features.py
│   ├── ranking.py
│   ├── honeypot.py
│   └── output.py
├── rank.py
├── validate_submission.py
├── submission.csv
├── submission_metadata.yaml
└── notebooks/
    └── exploration.ipynb
```

#### Day 16 — PDF Deck Creation
**Create a 6-slide deck explaining your approach:**

Slide 1: **Title**
- Team name, problem statement, deadline

Slide 2: **The Challenge**
- 100K candidates, rank top 100
- Honeypot traps
- 5 min execution limit

Slide 3: **Your Architecture**
- Feature engineering pipeline (show diagram)
- Scoring formula (show math)
- Honeypot detection strategy

Slide 4: **Key Design Decisions**
- Why sentence-transformers (not GPT-4 per candidate)
- Why behavioral signals matter
- How you catch traps

Slide 5: **Results**
- Top 10 candidates snapshot
- Honeypot detection rate
- Runtime: X sec for 100K

Slide 6: **What You Learned**
- Lessons from dataset exploration
- Tradeoffs made (quality vs speed)

#### Day 17 — Fill submission_metadata.yaml
```yaml
team_name: "Sel's Hackathon Entry"
primary_contact:
  name: "Selva Meenakshi Kannan"
  email: "your_email@example.com"
  phone: "+91-XXXXXXXXXX"

team_members:
  - name: "Selva Meenakshi Kannan"
    email: "your_email@example.com"
    role: "Solo"

github_repo: "https://github.com/YOUR_USERNAME/redrob-ranker"
sandbox_link: "https://huggingface.co/spaces/YOUR_USERNAME/redrob-ranker"
reproduce_command: "python rank.py --candidates ./candidates.jsonl.gz --out ./submission.csv"

compute:
  platform: "Local CPU"
  cpu_cores: 8
  ram_gb: 16
  python_version: "3.10"
  os: "Ubuntu/macOS"
  uses_gpu_for_inference: false
  has_network_during_ranking: false
  pre_computation_required: false
  pre_computation_time_minutes: 0

ai_tools_used:
  - "Claude"
  - "GitHub Copilot"

ai_usage_summary: |
  Used Claude for architectural guidance and code review. Used Copilot for 
  autocomplete. No candidate data fed to any LLM during ranking. All ranking 
  logic is deterministic Python with sentence-transformers embeddings.

methodology_summary: |
  Hybrid semantic + behavioral ranker. 40% embedding similarity vs JD, 20% skill 
  match, 15% experience fit, 15% education tier, 10% career trajectory. Behavioral 
  modifier (0.4–1.0x) based on activity and engagement. Honeypot detection via 
  profile contradiction flags. Runs in ~3 min for 100K candidates on CPU.

declarations:
  read_submission_spec: true
  code_is_original_work: true
  no_collusion: true
  honeypot_check_done: true
  reproduction_tested: true
```

#### Day 18 — Create Sandbox (HuggingFace Spaces)
- [ ] Create a Streamlit app for interactive testing:
  ```python
  # streamlit_app.py
  import streamlit as st
  import json
  from src.loader import load_candidates
  from src.ranking import Ranker
  
  st.title("Redrob Ranker — Live Demo")
  
  st.write("Upload a sample JSONL file or use example:")
  uploaded = st.file_uploader("candidates.jsonl", type="jsonl")
  
  if uploaded:
      candidates = [json.loads(line) for line in uploaded]
      st.write(f"Loaded {len(candidates)} candidates")
      
      ranker = Ranker()
      ranked = ranker.rank_candidates(candidates, JD_TEXT)
      
      st.dataframe(ranked[:10])
  ```
  
- [ ] Deploy to HuggingFace Spaces
- [ ] Test manually with 50 candidates
- [ ] Update sandbox_link in metadata.yaml

#### Day 19 — Final Testing
- [ ] Ensure submission.csv passes validator:
  ```bash
  python validate_submission.py submission.csv
  ```
- [ ] Check that code runs end-to-end in <5 min:
  ```bash
  time python rank.py
  ```
- [ ] Spot-check reasoning: pick 10 random rows, verify reasoning is:
  - Specific to that candidate
  - Not hallucinated (all skills/companies exist in profile)
  - Honest about why they ranked high/low

#### Day 20 — Code Cleanup & Documentation
- [ ] Add docstrings to all functions
- [ ] Add comments explaining complex logic
- [ ] Create ARCHITECTURE.md explaining design
- [ ] Update README with full usage example
- [ ] Check: can someone else run `python rank.py` and get same results?

#### Day 21 — Final GitHub Push
```bash
git add -A
git commit -m "Final submission: tested, documented, validated"
git push origin main
```

#### Day 22 — Pre-Submission Checklist
- [ ] GitHub repo public and has README
- [ ] Sandbox link works
- [ ] submission.csv has exactly 100 rows + header
- [ ] Ranks are 1–100 with no duplicates
- [ ] Scores non-increasing with rank
- [ ] All candidate_ids valid and exist in dataset
- [ ] Reasoning strings are 1-2 sentences, not hallucinated
- [ ] submission_metadata.yaml filled completely
- [ ] validate_submission.py passes
- [ ] Code runs in <5 min locally
- [ ] PDF deck completed (6 slides)

#### Day 23 — SUBMIT!
- [ ] Go to hack2skill.com submission portal
- [ ] Upload:
  1. submission.csv
  2. PDF deck
  3. GitHub repo link
  4. Sandbox link
  5. submission_metadata.yaml content
- [ ] Double-check everything one last time
- [ ] SUBMIT before 02/07/2026 11:59 PM IST

---

## 💡 KEY INSIGHTS & TRAPS TO AVOID

### DO ✅
- **Read the full docs** — judges read submissions carefully
- **Test locally first** — don't assume it will work at evaluation time
- **Honest reasoning** — explain what you see, not what you wish was there
- **Honeypot detection** — catching 10+ fake profiles = big win
- **Behavioral signals** — activity/engagement matter A LOT
- **Career progression** — upward trajectory > title alone
- **Code quality** — clean, readable, well-documented code impresses

### DON'T ❌
- **Call Claude/GPT per candidate** — violates runtime constraint (instant fail)
- **Keyword matching only** — you'll miss semantic fits and catch honeypots poorly
- **Perfect scores** — real candidates have gaps; all 0.9+ looks fake
- **Hallucinated reasoning** — "he worked at Google" when profile says "Apple" = disqualified
- **Ignoring honeypots** — >10% honeypot rate = auto-disqualified
- **No comments/docs** — judges will ask you to defend your code
- **Submitting at 11:58 PM** — 20 min before deadline to fix issues

---

## 📞 SUPPORT

If you get stuck:
1. **Data issues**: Check candidate_schema.json + sample_candidates.json
2. **Runtime issues**: Profile with `cProfile`, optimize embedding batching
3. **Ranking quality**: Spot-check your top-100, manually compare to sample
4. **Honeypot detection**: Re-read redrob_signals_doc.docx for the 4 trap types

---

**You've got this! 23 days, clear roadmap, full toolkit. Let's build something great.** 🚀
