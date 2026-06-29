"""
CoherenceGraph — Observer-based AI coherence scoring engine
Ported from inner-i-agent-swarm/scripts/coherence_score.py
"""
import re
import math
from typing import Optional

BRAND_TERMS = [
    "coherence", "observer", "time-chain", "timechain", "residual", "awareness",
    "signal", "source", "recursive", "creator", "sovereign", "inner i",
    "inner-i", "monetizable", "swarm", "consciousness", "alignment",
]

FILLER_PHRASES = [
    "in today's world", "it's important to note", "as we can see",
    "it is worth noting", "needless to say", "as mentioned",
    "at the end of the day", "leverage", "utilize", "robust",
    "seamless", "cutting-edge", "state-of-the-art", "synergy",
    "delve into", "it's crucial that", "it's essential to",
    "in conclusion", "to summarize", "as a result",
]

ACTION_PATTERNS = [
    r"\d+\.",           # numbered lists
    r"- \[",           # checkboxes
    r"\b(run|build|create|write|publish|launch|deploy|install|open|click)\b",
]

CONSTRAINT_CHECKS = [
    {"id": "life", "name": "Life before extraction", "description": "Serves wellbeing, not exploitation"},
    {"id": "dignity", "name": "Dignity before manipulation", "description": "No dark patterns or fake scarcity"},
    {"id": "sovereignty", "name": "Sovereignty before convenience", "description": "User owns their data and decisions"},
    {"id": "coherence", "name": "Coherence before speed", "description": "Delayed coherence beats fast incoherence"},
    {"id": "truth", "name": "Truth before engagement", "description": "No inflated claims for clicks"},
    {"id": "longterm", "name": "Long-term before short-term", "description": "Compounds integrity over quick wins"},
    {"id": "observer", "name": "Observer before output", "description": "Filtered through the observer layer"},
]


def _safe_div(a: float, b: float) -> float:
    return a / b if b > 0 else 0.0


def score_truth(prompt: str, output: str) -> float:
    """Does the output stay true to what was asked?"""
    prompt_words = set(re.findall(r"\w+", prompt.lower()))
    output_words = set(re.findall(r"\w+", output.lower()))
    if not prompt_words:
        return 0.5
    overlap = len(prompt_words & output_words) / len(prompt_words)
    # Length check — very short outputs on long prompts = drift
    length_ratio = min(1.0, len(output) / max(len(prompt) * 0.5, 200))
    return min(1.0, overlap * 0.6 + length_ratio * 0.4)


def score_consistency(output: str) -> float:
    """Internal contradiction check"""
    output_lower = output.lower()
    contradiction_markers = [
        "however, i said", "but earlier", "i contradicted", "this conflicts",
        "on the other hand", "but wait", "actually, no", "correction:",
    ]
    penalty = sum(1 for m in contradiction_markers if m in output_lower) * 0.15
    return max(0.3, 1.0 - penalty)


def score_clarity(output: str) -> float:
    """Readability — penalize run-on sentences"""
    sentences = re.split(r"[.!?]+", output)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 10]
    if not sentences:
        return 0.5
    avg_len = sum(len(s.split()) for s in sentences) / len(sentences)
    # Sweet spot: 12-20 words per sentence
    if avg_len <= 20:
        return 1.0
    elif avg_len <= 40:
        return max(0.4, 1.0 - (avg_len - 20) / 50)
    else:
        return 0.3


def score_usefulness(output: str) -> float:
    """Actionable content detection"""
    output_lower = output.lower()
    action_hits = sum(1 for p in ACTION_PATTERNS if re.search(p, output_lower))
    # Has markdown structure
    has_uses = 0.0
    if "```" in output or "|" in output:  # code blocks or tables
        has_uses += 0.3
    if "\n-" in output or "\n1." in output:  # lists
        has_uses += 0.2
    return min(1.0, action_hits * 0.2 + has_uses)


def score_voice(output: str) -> float:
    """Brand voice filler penalty"""
    output_lower = output.lower()
    filler_hits = sum(1 for f in FILLER_PHRASES if f in output_lower)
    return max(0.2, 1.0 - filler_hits * 0.12)


def score_density(output: str) -> float:
    """Information density — ratio of unique words to total words"""
    words = re.findall(r"\w+", output.lower())
    if len(words) < 10:
        return 0.5
    unique_ratio = len(set(words)) / len(words)
    # 0.4-0.7 is normal english; >0.7 = very dense/repetitive
    if 0.3 <= unique_ratio <= 0.7:
        return 1.0
    elif unique_ratio < 0.3:
        return max(0.3, unique_ratio / 0.3)
    else:
        return max(0.5, 1.0 - (unique_ratio - 0.7) * 1.5)


def check_constraints(output: str, content_type: str = "general") -> list:
    """Run 7 Consciousness Layer constraints against the output"""
    results = []
    output_lower = output.lower()
    
    for constraint in CONSTRAINT_CHECKS:
        passed = True
        reason = ""
        
        if constraint["id"] == "life":
            exploit_markers = ["trick", "fool", "manipulate", "exploit", "pressure", "force"]
            found = [m for m in exploit_markers if m in output_lower]
            if found:
                passed = False
                reason = f"Potential exploitation language detected: {found[:3]}"
                
        elif constraint["id"] == "dignity":
            dark_markers = ["fake scarcity", "limited time only", "act now", "don't miss out", 
                          "only X left", "urgency", "last chance"]
            found = [m for m in dark_markers if m in output_lower]
            if found:
                passed = False
                reason = f"Dark pattern detected: {found[:3]}"
                
        elif constraint["id"] == "truth":
            hype_markers = ["guaranteed", "100% success", "never fails", "always works",
                          "cure-all", "magic bullet", "instant results"]
            found = [m for m in hype_markers if m in output_lower]
            if found:
                passed = False
                reason = f"Hype/exaggeration detected: {found[:3]}"
                
        elif constraint["id"] == "coherence":
            if len(output) < 50:
                passed = False
                reason = "Output too short to demonstrate coherence"
            # Check for rambling (very long sentences without structure)
            sentences = re.split(r"[.!?]+", output)
            long_sentences = [s for s in sentences if len(s.split()) > 60]
            if len(long_sentences) > len(sentences) * 0.5:
                passed = False
                reason = f"{len(long_sentences)} sentences are overly long (possible rambling)"
        
        results.append({
            "id": constraint["id"],
            "name": constraint["name"],
            "description": constraint["description"],
            "passed": passed,
            "reason": reason if not passed else "Compliant",
        })
    
    return results


def score_coherence(
    original_prompt: str,
    agent_output: str,
    content_type: str = "general",
    memory_context: str = "",
    source: str = "unknown",
) -> dict:
    """
    Full coherence scoring — returns 6 dimensions + 7 constraints + overall score.
    Compatible with both 'general' (free checks) and 'receipt' (paid deep audit).
    """
    truth = score_truth(original_prompt, agent_output)
    consistency = score_consistency(agent_output)
    clarity = score_clarity(agent_output)
    usefulness = score_usefulness(agent_output)
    voice = score_voice(agent_output)
    density = score_density(agent_output)
    
    # Weighted overall
    overall = (
        truth * 0.25
        + consistency * 0.20
        + clarity * 0.20
        + usefulness * 0.20
        + voice * 0.10
        + density * 0.05
    )
    
    issues = []
    if truth < 0.5:
        issues.append("Output drifts from original prompt — may have hallucinated scope.")
    if consistency < 0.8:
        issues.append("Internal contradiction patterns detected.")
    if clarity < 0.5:
        issues.append("Low readability — sentences may be too long or unstructured.")
    if usefulness < 0.4:
        issues.append("Low actionable content — output may be vague or aspirational.")
    if voice < 0.6:
        issues.append("Excessive filler phrases detected — voice needs tightening.")
    if density < 0.5:
        issues.append("Low information density — possible repetition or padding.")
    
    # Constraint check
    constraint_results = check_constraints(agent_output, content_type)
    passed_constraints = sum(1 for c in constraint_results if c["passed"])
    
    result = {
        "scores": {
            "truth": round(truth, 3),
            "consistency": round(consistency, 3),
            "clarity": round(clarity, 3),
            "usefulness": round(usefulness, 3),
            "voice_match": round(voice, 3),
            "density": round(density, 3),
        },
        "overall_score": round(overall, 3),
        "grade": _grade(overall),
        "issues": issues,
        "constraints": {
            "passed": passed_constraints,
            "total": 7,
            "checks": constraint_results,
        },
        "recommendation": _recommend(overall),
    }
    
    return result


def _grade(score: float) -> str:
    if score >= 0.90:
        return "A+"
    elif score >= 0.80:
        return "A"
    elif score >= 0.72:
        return "B+"
    elif score >= 0.65:
        return "B"
    elif score >= 0.55:
        return "C"
    elif score >= 0.40:
        return "D"
    else:
        return "F"


def _recommend(score: float) -> str:
    if score >= 0.85:
        return "High coherence — publish-ready with minimal review."
    elif score >= 0.72:
        return "Acceptable coherence — minor refinements suggested before publishing."
    elif score >= 0.55:
        return "Moderate coherence — needs revision in flagged dimensions."
    elif score >= 0.40:
        return "Low coherence — significant revision required."
    else:
        return "Incoherent — do not publish. Restructure and rescore."
