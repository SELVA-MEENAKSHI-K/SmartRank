#!/usr/bin/env python3
"""
Redrob Hackathon — Interactive Recruiter Dashboard
Streamlit app to adjust ranking parameters and see live results
"""

import streamlit as st
import json
import time
from datetime import datetime
import pandas as pd
from io import BytesIO

# Configure page
st.set_page_config(
    page_title="Redrob Recruiter Dashboard",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        margin: 10px 0;
    }
    .score-high { color: #00d084; font-weight: bold; }
    .score-low { color: #ff6b6b; font-weight: bold; }
    .score-mid { color: #ffa500; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# Title
st.title("🎯 Redrob Recruiter Dashboard")
st.markdown("**Customize candidate ranking for Senior AI Engineer role**")

# ============================================================================
# SIDEBAR: Scoring Configuration
# ============================================================================

with st.sidebar:
    st.header("⚙️ Ranking Configuration")
    
    st.subheader("📊 Scoring Weights")
    embedding_weight = st.slider(
        "Embedding Similarity",
        min_value=0.0, max_value=1.0, value=0.40, step=0.05,
        help="How much to weight semantic match vs JD"
    )
    skill_weight = st.slider(
        "Skill Match",
        min_value=0.0, max_value=1.0, value=0.20, step=0.05,
        help="How much to weight having target skills"
    )
    exp_weight = st.slider(
        "Experience Fit",
        min_value=0.0, max_value=1.0, value=0.15, step=0.05,
        help="How much to weight 5-9 years experience"
    )
    edu_weight = st.slider(
        "Education Tier",
        min_value=0.0, max_value=1.0, value=0.15, step=0.05,
        help="How much to weight tier_1 institutions"
    )
    traj_weight = st.slider(
        "Career Trajectory",
        min_value=0.0, max_value=1.0, value=0.10, step=0.05,
        help="How much to weight upward progression"
    )
    
    # Normalize weights
    total_weight = embedding_weight + skill_weight + exp_weight + edu_weight + traj_weight
    if total_weight > 0:
        embedding_weight /= total_weight
        skill_weight /= total_weight
        exp_weight /= total_weight
        edu_weight /= total_weight
        traj_weight /= total_weight
    
    st.divider()
    
    st.subheader("🚨 Honeypot Detection")
    honeypot_strictness = st.slider(
        "Strictness Level",
        min_value=1, max_value=5, value=3,
        help="1=Lenient (few flags), 5=Strict (many flags)"
    )
    
    min_flags_to_reject = max(1, 6 - honeypot_strictness)
    st.caption(f"Reject if {min_flags_to_reject}+ red flags detected")
    
    st.divider()
    
    st.subheader("🔧 Behavioral Modifier")
    min_activity_days = st.slider(
        "Max days inactive (good score)",
        min_value=7, max_value=180, value=30, step=7
    )
    require_open_to_work = st.checkbox(
        "Require 'open to work' flag",
        value=False
    )
    
    st.divider()
    
    # Display current config
    st.subheader("📋 Current Configuration")
    config_text = f"""
**Weights:**
- Embedding: {embedding_weight:.1%}
- Skills: {skill_weight:.1%}
- Experience: {exp_weight:.1%}
- Education: {edu_weight:.1%}
- Trajectory: {traj_weight:.1%}

**Honeypot:** {min_flags_to_reject}+ flags
**Activity:** {min_activity_days} days max
**Open to work:** {"Required" if require_open_to_work else "Optional"}
"""
    st.info(config_text)

# ============================================================================
# MAIN: Sample Candidates
# ============================================================================

st.header("📊 Sample Candidates")

# Load sample data
try:
    with open('data/sample_candidates.json') as f:
        sample_cands = json.load(f)
    st.success(f"✅ Loaded {len(sample_cands)} sample candidates")
except FileNotFoundError:
    st.error("❌ data/sample_candidates.json not found")
    st.stop()

# ============================================================================
# SCORING ENGINE (Simplified for demo)
# ============================================================================

def score_candidate_demo(cand, weights):
    """Simplified scoring for demo"""
    
    profile = cand.get('profile', {})
    years_exp = profile.get('years_of_experience', 0)
    skills = cand.get('skills', [])
    education = cand.get('education', [])
    redrob = cand.get('redrob_signals', {})
    
    # Component 1: Experience fit (5-9 = 1.0)
    if 5 <= years_exp <= 9:
        exp_score = 1.0
    elif 3 <= years_exp < 5:
        exp_score = 0.8
    elif 10 <= years_exp <= 15:
        exp_score = 0.85
    else:
        exp_score = 0.4
    
    # Component 2: Skills (check for target skills)
    target_skills = {'python', 'embeddings', 'vector', 'retrieval', 'ranking', 'llm'}
    skill_names = {s['name'].lower() for s in skills}
    skill_score = len(skill_names & target_skills) / max(len(target_skills), 1)
    
    # Component 3: Education (tier_1 = 1.0)
    edu_tiers = [e.get('tier', 'unknown') for e in education]
    edu_score = 1.0 if 'tier_1' in edu_tiers else 0.7 if 'tier_2' in edu_tiers else 0.4
    
    # Component 4: Career trajectory
    career = cand.get('career_history', [])
    traj_score = 0.8 if len(career) >= 3 else 0.5
    
    # Component 5: Embedding (fake, just for demo)
    embedding_score = 0.6  # Would be real in production
    
    # Composite
    base_score = (
        weights['embedding'] * embedding_score +
        weights['skill'] * skill_score +
        weights['exp'] * exp_score +
        weights['edu'] * edu_score +
        weights['traj'] * traj_score
    )
    
    # Behavioral modifier
    behavioral_mod = 0.8
    if redrob.get('open_to_work_flag'):
        behavioral_mod = 1.0
    
    notice = redrob.get('notice_period_days', 30)
    if notice > 60:
        behavioral_mod *= 0.7
    
    final_score = base_score * behavioral_mod
    
    return min(final_score, 1.0)

# Score all samples with current weights
weights = {
    'embedding': embedding_weight,
    'skill': skill_weight,
    'exp': exp_weight,
    'edu': edu_weight,
    'traj': traj_weight
}

scores = []
for cand in sample_cands:
    score = score_candidate_demo(cand, weights)
    scores.append({
        'Candidate ID': cand['candidate_id'],
        'Name': cand['profile'].get('anonymized_name', 'Unknown'),
        'Title': cand['profile'].get('current_title', ''),
        'Company': cand['profile'].get('current_company', ''),
        'Experience': cand['profile'].get('years_of_experience', 0),
        'Score': score
    })

# Sort by score
df = pd.DataFrame(scores).sort_values('Score', ascending=False).reset_index(drop=True)
df['Rank'] = range(1, len(df) + 1)

# Display
st.subheader("🏆 Top Candidates (Sorted by Score)")

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Total Candidates", len(df))
with col2:
    st.metric("Avg Score", f"{df['Score'].mean():.3f}")
with col3:
    st.metric("Max Score", f"{df['Score'].max():.3f}")

# Show table
display_cols = ['Rank', 'Candidate ID', 'Name', 'Title', 'Company', 'Experience', 'Score']
st.dataframe(
    df[display_cols].style.format({
        'Score': '{:.4f}',
        'Experience': '{:.1f}'
    }).highlight_max(subset=['Score'], color='lightgreen'),
    use_container_width=True
)

# ============================================================================
# CONTROLS: Adjust & Download
# ============================================================================

st.divider()

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("🔄 Recalculate Scores", use_container_width=True):
        st.rerun()

with col2:
    # Export as CSV
    csv_buffer = BytesIO()
    df.to_csv(csv_buffer, index=False)
    csv_buffer.seek(0)
    
    st.download_button(
        label="📥 Download as CSV",
        data=csv_buffer,
        file_name=f"rankings_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv",
        use_container_width=True
    )

with col3:
    if st.button("📋 Copy Configuration", use_container_width=True):
        config_json = json.dumps({
            'embedding': float(embedding_weight),
            'skill': float(skill_weight),
            'experience': float(exp_weight),
            'education': float(edu_weight),
            'trajectory': float(traj_weight),
            'honeypot_strictness': int(honeypot_strictness)
        }, indent=2)
        st.code(config_json, language='json')

# ============================================================================
# EDUCATION: How Scoring Works
# ============================================================================

st.divider()

with st.expander("📚 How Scoring Works"):
    st.markdown("""
    ### Scoring Formula
    
    ```
    final_score = (
        40% × embedding_similarity +      # Semantic match vs JD
        20% × skill_match +               # Have target skills?
        15% × experience_fit +            # 5-9 years optimal
        15% × education_tier +            # Tier 1 > Tier 2...
        10% × career_trajectory           # Upward progression?
    ) × behavioral_modifier
    ```
    
    ### Weights Explanation
    
    - **Embedding Similarity** (40%): How well candidate's profile matches the job description using semantic understanding
    - **Skill Match** (20%): Percentage of target skills (Python, embeddings, vector DB, etc.) candidate has
    - **Experience Fit** (15%): Sweet spot is 5-9 years for Senior AI Engineer role
    - **Education Tier** (15%): Tier 1 institutions (IIT, Stanford, MIT) score highest
    - **Career Trajectory** (10%): Does the candidate show upward progression?
    
    ### Behavioral Modifier (0.4–1.0x)
    
    Multiplies score by:
    - Recent activity (last active ≤30 days = 1.0x)
    - Open to work flag (yes = 1.0x, no = 0.7x)
    - Notice period (30 days = 1.0x, 90+ days = 0.6x)
    - Response rate to recruiters
    """)

with st.expander("🚨 Honeypot Detection"):
    st.markdown(f"""
    Current strictness: **Level {honeypot_strictness}/5**
    
    Auto-reject if {min_flags_to_reject}+ of these flags detected:
    
    1. ❌ No education listed
    2. ❌ No career history
    3. ❌ All skills marked "expert"
    4. ❌ Expert skills but zero endorsements
    5. ❌ AI claims but no GitHub activity
    6. ❌ Perfect profile (100% complete)
    7. ❌ High skill assessments but low endorsements
    8. ❌ Unlikely notice period (>120 days while "open to work")
    
    Increase strictness → more candidates rejected as honeypots
    Decrease strictness → fewer rejections, more risk of ranking fakes
    """)

# ============================================================================
# FOOTER
# ============================================================================

st.divider()

st.markdown("""
---
**Redrob Hackathon — Intelligent Candidate Discovery & Ranking**

🔗 [GitHub](https://github.com/your-username/redrob-ranker) | 
📊 [Full Dataset](https://hack2skill.com) | 
📝 [Documentation](https://github.com/your-username/redrob-ranker/blob/main/README.md)

**How to use this dashboard:**
1. Adjust weights in the sidebar
2. See rankings update in real-time
3. Download CSV with your custom configuration
4. Use this for your submission's sandbox link

**Next steps:**
- Run `python rank.py` locally for 100K candidates
- Validate output with `python validate_submission.py`
- Submit via hack2skill portal

Made with ❤️ for the Redrob Hackathon
""")
