def aggregate_scores(technical_analysis: dict, rag_analysis: dict) -> dict:
    technical_score = technical_analysis.get("technical_score", 0)
    structure_score = technical_analysis.get("structure_score", 0)
    content_score = rag_analysis.get("content_score", 0)
    intent_score = rag_analysis.get("intent_score", 0)

    overall_score = round(
        (technical_score * 0.25) +
        (structure_score * 0.20) +
        (content_score * 0.30) +
        (intent_score * 0.25)
    )

    if overall_score >= 80:
        grade = "A"
        grade_label = "Excellent"
    elif overall_score >= 65:
        grade = "B"
        grade_label = "Good"
    elif overall_score >= 50:
        grade = "C"
        grade_label = "Needs Improvement"
    else:
        grade = "D"
        grade_label = "Poor"

    return {
        "overall_score": overall_score,
        "grade": grade,
        "grade_label": grade_label,
        "technical_score": technical_score,
        "structure_score": structure_score,
        "content_score": content_score,
        "intent_score": intent_score,
        "technical_issues": technical_analysis.get("technical_issues", []),
        "structure_issues": technical_analysis.get("structure_issues", []),
        "content_issues": rag_analysis.get("content_issues", []),
        "intent_issues": rag_analysis.get("intent_issues", []),
        "recommendations": rag_analysis.get("recommendations", []),
        "detected_intent": rag_analysis.get("detected_intent", ""),
        "sources": rag_analysis.get("sources", [])
    }