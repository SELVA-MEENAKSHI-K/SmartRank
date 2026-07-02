# Deploy Recruiter Dashboard to HuggingFace Spaces

## What is HuggingFace Spaces?
Free hosting for Streamlit apps. Perfect for your "sandbox link" requirement in submission.

---

## Step 1: Create HuggingFace Account (2 min)

1. Go to https://huggingface.co/join
2. Sign up with email or GitHub
3. Verify email

---

## Step 2: Create a New Space (3 min)

1. Go to https://huggingface.co/spaces
2. Click **"Create new Space"**
3. Fill in:
   - **Space name:** `redrob-ranker` (or any name)
   - **License:** Apache 2.0
   - **Space SDK:** Streamlit
   - **Private/Public:** Public

4. Click **"Create Space"** → It will create repo

---

## Step 3: Upload Files (5 min)

In the Space's file browser, upload:

```
app.py                          (main Streamlit app)
requirements.txt                (dependencies)
data/sample_candidates.json     (demo data, ~300KB)
```

**Don't upload:**
- candidates.jsonl.gz (too large for demo)
- rank.py (not needed for dashboard)

---

## Step 4: Configure Requirements (1 min)

In the Space, edit `requirements.txt`:

```
streamlit==1.28.0
pandas==2.0.0
sentence-transformers==2.2.2
torch==2.0.0
```

---

## Step 5: Done! 🎉

HuggingFace auto-deploys. Your Space URL:

```
https://huggingface.co/spaces/YOUR_USERNAME/redrob-ranker
```

Share this as your **sandbox link** in submission!

---

## What the App Does

✅ Load sample candidates
✅ Adjust scoring weights (4 sliders)
✅ See rankings update live
✅ Download CSV with custom config
✅ Learn how scoring works (expandable sections)

---

## If You Want Full 100K Processing

The Streamlit app can't handle 100K in the free tier (10 min timeout). But it's PERFECT for demos because:

- ✅ Shows your approach clearly
- ✅ Interactive + easy to tweak
- ✅ Judges can play with weights
- ✅ Proves the logic works

For 100K, they run `python rank.py` locally using your GitHub code.

---

## Troubleshooting

### "ModuleNotFoundError"
→ Check requirements.txt syntax, save, HuggingFace redeploys

### "App loads but shows no data"
→ Check data/sample_candidates.json exists in Space files

### "Too slow"
→ Normal for Streamlit + first load. ~5-10 sec is fine.

### "App crashes"
→ Check Space logs (click "Logs" tab), post error message

---

## What to Write in Your Submission

**Sandbox Link:**
```
https://huggingface.co/spaces/YOUR_USERNAME/redrob-ranker
```

**Sandbox Description:**
```
Interactive recruiter dashboard demonstrating the ranking approach.
Adjust scoring weights in real-time to see how rankings change.
This is a simplified demo on 50 candidates; the full system
ranks 100K candidates in ~4 minutes locally using Python.
```

---

## Next Steps

1. ✅ Deploy app to HuggingFace Spaces
2. ✅ Test it in browser
3. ✅ Copy Space URL
4. ✅ Use as sandbox_link in submission_metadata.yaml

---

**That's it!** Your dashboard is live. 🚀
