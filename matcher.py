"""Transparent, local keyword matching. No model, network, or personal-data storage."""
import re

# Curated examples: expand with community input, not inferred qualifications.
SKILLS = {
    "Recruitment": ("recruitment", "recruiting", "talent acquisition"),
    "Onboarding": ("onboarding", "induction"),
    "HR records": ("employee records", "personnel records", "hr records", "hris"),
    "Payroll": ("payroll", "payroll processing"),
    "Scheduling": ("scheduling", "rota", "rotas", "rostering"),
    "Excel": ("excel", "spreadsheets", "xlookup", "pivot tables"),
    "Data analysis": ("data analysis", "analytics", "reporting"),
    "Customer service": ("customer service", "customer support", "client service"),
    "Project coordination": ("project coordination", "project management"),
    "Communication": ("communication", "stakeholder management"),
    "Administration": ("administration", "administrative support"),
    "GDPR": ("gdpr", "data protection"),
    "Python": ("python",),
    "SQL": ("sql",),
    "Power BI": ("power bi", "powerbi"),
    "JavaScript": ("javascript", "typescript"),
    "CIPD": ("cipd",),
    "Leadership": ("leadership", "team management", "supervision"),
    "Training": ("training", "learning and development", "l&d"),
    "Problem solving": ("problem solving", "problem-solving"),
    "Microsoft Office": ("microsoft office", "microsoft 365", "office 365"),
    "Budgeting": ("budgeting", "budget management"),
    "Research": ("research", "research methods"),
    "Quality assurance": ("quality assurance", "quality control"),
    "Documentation": ("documentation", "record keeping"),
}

def contains(text, phrase):
    return bool(re.search(r"(?<!\w)" + re.escape(phrase) + r"(?!\w)", text, re.I))

def skill_signals(text):
    return [name for name, aliases in SKILLS.items() if any(contains(text, s) for s in aliases)]

SPONSOR_NEGATIVE = (
    r"\b(?:no|without) (?:visa |work visa |skilled worker )?sponsorship\b",
    r"\b(?:cannot|can't|unable to|do not|does not|not able to|will not|won't) (?:offer |provide |support |consider )?(?:visa |work visa |skilled worker )?sponsorship\b",
    r"\b(?:visa |work visa |skilled worker )?sponsorship (?:is )?(?:not available|not offered|unavailable|not provided)\b",
    r"\bnot (?:eligible|suitable) for (?:visa |skilled worker )?sponsorship\b",
    r"\bright to work[^.!?\n]{0,60}\bwithout sponsorship\b",
)
SPONSOR_POSITIVE = (
    r"\b(?:visa|work visa|skilled worker) sponsorship (?:is )?(?:available|offered|provided|supported)\b",
    r"\b(?:can|may|will) (?:offer|provide|consider|support) (?:visa|work visa|skilled worker) sponsorship\b",
    r"\b(?:eligible|suitable) for (?:visa|skilled worker) sponsorship\b",
    r"\bsponsorship (?:is )?(?:available|offered|provided)\b",
)

def sponsorship_signal(text):
    # Remove negative matches before searching for overlapping positive matches.
    negatives = []
    remaining = text
    for pattern in SPONSOR_NEGATIVE:
        negatives.extend(m.group(0) for m in re.finditer(pattern, remaining, re.I))
        remaining = re.sub(pattern, lambda m: " " * len(m.group(0)), remaining, flags=re.I)
    positives = [m.group(0) for p in SPONSOR_POSITIVE for m in re.finditer(p, remaining, re.I)]
    if negatives and positives:
        status = "Conflicting wording"
    elif negatives:
        status = "Negative wording"
    elif positives:
        status = "Possible sponsorship"
    else:
        status = "Not stated"
    return {"status": status, "evidence": list(dict.fromkeys(negatives + positives))[:4]}

def analyze(cv, description):
    """A score measures recognized skills mentioned in both texts, not hiring chances."""
    if not isinstance(cv, str) or not isinstance(description, str):
        raise ValueError("CV and job description must be text.")
    if not cv.strip() or not description.strip():
        raise ValueError("Enter both a CV and a job description.")
    if len(cv) > 100_000 or len(description) > 100_000:
        raise ValueError("Each text must be under 100,000 characters.")
    cv_skills = skill_signals(cv)
    requested = skill_signals(description)
    matched = [s for s in requested if s in cv_skills]
    missing = [s for s in requested if s not in cv_skills]
    return {
        "score": round(100 * len(matched) / len(requested)) if requested else None,
        "matched": matched,
        "missing": missing,
        "recognized_requirements": len(requested),
        "sponsorship": sponsorship_signal(description),
    }
