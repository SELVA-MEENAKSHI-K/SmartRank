# Complete Workflow — From Start to Submission

---

## 📋 WHAT YOU'RE BUILDING

**3 things for submission:**

1. **Python ranking script** (`rank.py`) — Processes 100K candidates in 4 min
2. **Streamlit recruiter dashboard** (`app.py`) — Interactive sandbox for judges
3. **GitHub repository** — Clean code + documentation

---

## 🚀 WORKFLOW (23 Days)

### **Phase 1: Setup (Days 1-2) — 1 hour total**

```
✓ Download code files from /mnt/user-data/outputs/
✓ Copy dataset (candidates.jsonl.gz, job_description.docx)
✓ pip install -r requirements.txt
✓ Test: python rank.py --candidates data/sample_candidates.json
✓ Verify: test_submission.csv generated (100 rows)
```

**Output**: Working local ranking system ✅

---

### **Phase 2: Streamlit Dashboard (Days 3-4) — 2 hours**

```
✓ Deploy app.py to HuggingFace Spaces (free)
✓ Adjust scoring weights live in browser
✓ Download CSV with custom config
✓ Copy HF Space URL for submission
```

**Output**: Interactive sandbox link ✅

**How to deploy (see DEPLOY_TO_HUGGINGFACE.md):**
1. Create HuggingFace account
2. Create new Space (Streamlit)
3. Upload: app.py, requirements.txt, data/sample_candidates.json
4. Get URL: `https://huggingface.co/spaces/USERNAME/redrob-ranker`

---

### **Phase 3: Tune & Optimize (Days 5-14) — 20 hours**

```
✓ Run python rank.py on full 100K candidates
✓ Review top 20–30 candidates (do they make sense?)
✓ Adjust scoring weights based on results
✓ Check honeypot detection (should catch ~70%)
✓ Verify runtime < 5 minutes
✓ Verify output format (validate_submission.py passes)
```

**Output**: Fine-tuned submission.csv ✅

---

### **Phase 4: GitHub + Documentation (Days 15-20) — 5 hours**

```
✓ Create GitHub repo (redrob-ranker)
✓ Push code: rank.py, src/, requirements.txt, README.md
✓ Add ARCHITECTURE.md (explain your approach)
✓ Create PDF deck (6 slides): approach, results, learnings
✓ Fill submission_metadata.yaml
```

**Output**: Public GitHub repo + PDF deck ✅

---

### **Phase 5: Final Validation (Days 21-23) — 3 hours**

```
✓ python rank.py → submission.csv
✓ python validate_submission.py submission.csv
✓ Spot-check: top 10 candidates (honest, not hallucinated)
✓ Honeypot rate < 10% in top 100
✓ Test sandbox link (HF Space loads in browser)
✓ Test GitHub (clone, run, works)
✓ SUBMIT via hack2skill portal
```

**Output**: Submission accepted ✅

---

## 📁 FILE STRUCTURE (Final)

```
redrob-ranker/
├── rank.py                          # Run this for full ranking
├── app.py                           # Streamlit dashboard
├── validate_submission.py           # Format validator
├── requirements.txt                 # pip install
├── README.md                        # Getting started
├── ARCHITECTURE.md                  # How it works (explain your approach)
│
├── src/
│   ├── __init__.py
│   ├── loader.py                    # Load candidates.jsonl
│   └── ranking.py                   # Scoring engine
│
├── data/
│   ├── candidates.jsonl.gz          # 100K candidates (52 MB)
│   ├── job_description.docx         # Senior AI Engineer JD
│   └── sample_candidates.json       # 50 candidates for testing
│
├── submission/
│   ├── submission.csv               # Generated output (top 100 ranked)
│   ├── submission_metadata.yaml     # Metadata (team name, GitHub, etc.)
│   └── approach.pdf                 # PDF deck (6 slides)
│
└── .github/
    └── workflows/
        └── test.yml                 # Optional: auto-run tests on push
```

---

## 🎯 SUBMISSION REQUIREMENTS (Checklist)

### **CSV Output (submission.csv)**
- [ ] Header: candidate_id, rank, score, reasoning
- [ ] Exactly 100 data rows (ranks 1–100)
- [ ] All candidate_ids valid (CAND_XXXXXXX format)
- [ ] Scores non-increasing with rank
- [ ] Reasoning: 1–2 sentences, specific, not hallucinated
- [ ] Validates: `python validate_submission.py submission.csv` ✅

### **GitHub Repository**
- [ ] Public (judges can access)
- [ ] README.md with setup + usage
- [ ] Clean code (no junk files)
- [ ] ARCHITECTURE.md explaining approach
- [ ] requirements.txt with all dependencies
- [ ] Code runs end-to-end in <5 min locally

### **PDF Deck (6 slides)**
- [ ] Slide 1: Title + problem statement
- [ ] Slide 2: Architecture diagram
- [ ] Slide 3: Scoring formula + components
- [ ] Slide 4: Honeypot detection strategy
- [ ] Slide 5: Results & learnings
- [ ] Slide 6: Q&A / contact info

### **Sandbox Link (HuggingFace Spaces)**
- [ ] Streamlit app deployed & live
- [ ] Can adjust weights, see results
- [ ] Loads without errors in browser
- [ ] URL works for 30 days+

### **Metadata (submission_metadata.yaml)**
- [ ] Team name + members
- [ ] GitHub repo URL
- [ ] Sandbox link
- [ ] Reproduce command
- [ ] AI tools declaration (Claude, Copilot, etc.)
- [ ] Methodology summary (200 words)
- [ ] All declarations checked ✅

---

## 📊 SCORING FORMULA (Explain This in Your Deck)

```
final_score = (
    0.40 × embedding_similarity +      # Semantic match
    0.20 × skill_match +               # Have target skills
    0.15 × experience_fit +            # 5-9 years optimal
    0.15 × education_tier +            # tier_1 > tier_2
    0.10 × career_trajectory           # Upward progression
) × behavioral_modifier ×              # Activity (0.4–1.0x)
(1 - honeypot_penalty)                 # Flag contradictions
```

**Why this formula:**
- ✅ Semantic matching catches skills beyond keywords
- ✅ Behavioral signals predict availability + hiring likelihood
- ✅ Career trajectory shows real-world growth
- ✅ Education tier correlates with strong candidates
- ✅ Honeypot detection avoids fake profiles

---

## 🚨 COMMON MISTAKES TO AVOID

❌ **Calling LLM per candidate** → Timeout guaranteed
❌ **All scores same** → No differentiation
❌ **Honeypot rate >10%** → Auto-disqualified
❌ **Hallucinated reasoning** → "Worked at X" when profile says "Y"
❌ **No validation** → Format errors caught at submission
❌ **Submitting at 11:55 PM** → No time to fix critical bugs
❌ **Private GitHub** → Judges can't review code
❌ **Sandbox link broken** → Can't demo your work

---

## ✅ YOUR CHECKLIST (Use This!)

### Before Submitting
- [ ] submission.csv passes validate_submission.py
- [ ] Top 20 candidates manually reviewed (make sense?)
- [ ] Honeypot rate < 10% (count "Honeypot" in reasoning)
- [ ] GitHub repo cloned, code runs locally
- [ ] Sandbox link loads in browser
- [ ] PDF deck has 6 slides (clear + concise)
- [ ] submission_metadata.yaml complete
- [ ] No API keys in code
- [ ] No sensitive data in code
- [ ] README updated with usage examples

### Day Before Submission
- [ ] Everything above: ✅
- [ ] Run rank.py one more time
- [ ] Verify CSV is correct
- [ ] Test sandbox link
- [ ] Verify GitHub is public
- [ ] Print submission checklist (next section)

### Day of Submission (Before 11:59 PM IST)
- [ ] Go to hack2skill.com submission portal
- [ ] Upload submission.csv
- [ ] Upload PDF deck
- [ ] Paste GitHub repo URL
- [ ] Paste sandbox link
- [ ] Fill metadata (copy from yaml)
- [ ] Review everything
- [ ] **SUBMIT** (not just save draft!)

---

## 📞 If You Get Stuck

| Problem | Solution |
|---|---|
| "ModuleNotFoundError" | `pip install -r requirements.txt` |
| "candidates.jsonl not found" | Check file path: `ls -lh data/` |
| "Memory error" | Dataset needs ~6 GB; check available RAM |
| "Runtime too slow" | Batch embeddings, profile with cProfile |
| "HF Space not loading" | Check requirements.txt, view logs |
| "CSV validation fails" | Run: `python validate_submission.py` (tells you what's wrong) |

---

## 🎓 WHAT JUDGES WILL DO

**Stage 1: Auto-validation**
- ✅ CSV format check (pass/fail)
- ✅ Honeypot rate (>10% = reject)

**Stage 2: Code review**
- ✅ GitHub access (code readable?)
- ✅ No API key leaks
- ✅ Runs in <5 min on CPU
- ✅ Reasoning honest (not hallucinated)

**Stage 3: Sandbox test**
- ✅ HF Space loads
- ✅ Can adjust weights
- ✅ Results make sense

**Stage 4: Interview (if top 50)**
- ✅ Walk through your architecture
- ✅ Explain design choices
- ✅ Defend your honeypot detection
- ✅ Show understanding of data

---

## 💪 YOU'VE GOT THIS!

- ✅ Complete code ready
- ✅ 23-day roadmap clear
- ✅ Deployment guide provided
- ✅ Checklist ready

**Now execute!** 🚀

---

**Questions?** Re-read DAY_1_CHECKLIST.md or REDROB_ROADMAP.md

**Ready?** Follow the 5 phases above, one day at a time.

**Let's build something great!** 🎉
