from transformers import BertTokenizer, BertModel
from sklearn.metrics.pairwise import cosine_similarity
import torch
import pandas as pd

# Load BERT model and tokenizer once
tokenizer = BertTokenizer.from_pretrained('bert-base-uncased')
model = BertModel.from_pretrained('bert-base-uncased')

def get_embedding(text):
    """Generate BERT embedding vector for given text"""
    inputs = tokenizer(text, return_tensors='pt', truncation=True, padding=True)
    with torch.no_grad():
        outputs = model(**inputs)
    return outputs.last_hidden_state.mean(dim=1)

def analyze_resume(resume_text, interested_roles=None, csv_file='analysis/job_roles.csv'):
    """
    Compare resume text with job dataset.
    Returns:
      - top_roles: top 3 job matches
      - skill_gap_data: list of missing skills for interested roles
    """
    df = pd.read_csv(csv_file)

    # Combine textual fields for semantic comparison
    df['combined'] = (
        df['Skills'].fillna('') + ' ' +
        df['Responsibilities'].fillna('') + ' ' +
        df['Keywords'].fillna('')
    )

    resume_emb = get_embedding(resume_text)
    results = []

    for _, row in df.iterrows():
        job_title = row['Title']
        exp_level = row['ExperienceLevel']
        job_text = row['combined']

        # Calculate similarity using BERT embeddings
        job_emb = get_embedding(job_text)
        similarity = cosine_similarity(resume_emb, job_emb)[0][0]

        # Detect missing skills
        required_skills = [s.strip().lower() for s in row['Skills'].split(';') if s.strip()]
        missing_skills = [s for s in required_skills if s not in resume_text.lower()]

        results.append({
            "job_title": job_title,
            "exp_level": exp_level,
            "similarity": round(float(similarity), 3),
            "missing_skills": missing_skills
        })

    # ✅ Top 3 similar roles
    top_roles = sorted(results, key=lambda x: x["similarity"], reverse=True)[:10]

    # ✅ Skill gap analysis for interested roles
    skill_gap_data = []
    if interested_roles:
        interested_roles = [r.strip().lower() for r in interested_roles if r.strip()]
        for role in interested_roles:
            matched = next((r for r in results if r["job_title"].lower() == role), None)
            if matched:
                skill_gap_data.append({
                    "interested_role": matched["job_title"],
                    "missing_skills": matched["missing_skills"] or ["No major gaps"]
                })
            else:
                skill_gap_data.append({
                    "interested_role": role.title(),
                    "missing_skills": ["Job not found in dataset"]
                })

    return top_roles, skill_gap_data
