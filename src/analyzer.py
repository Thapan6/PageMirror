def analyze_technical(page_data: dict) -> dict:
    """
    Rule based technical and structure scoring.
    Returns scores and list of issues found.
    """
    issues = []
    score = 100

    # Meta title checks
    meta_title = page_data.get("meta_title", "")
    if not meta_title:
        issues.append({
            "type": "technical",
            "severity": "high",
            "issue": "Meta title is missing",
            "fix": "Add a descriptive meta title between 50-60 characters"
        })
        score -= 15
    elif len(meta_title) < 30:
        issues.append({
            "type": "technical",
            "severity": "medium",
            "issue": f"Meta title too short ({len(meta_title)} chars)",
            "fix": "Meta title should be between 50-60 characters"
        })
        score -= 8
    elif len(meta_title) > 60:
        issues.append({
            "type": "technical",
            "severity": "medium",
            "issue": f"Meta title too long ({len(meta_title)} chars)",
            "fix": "Meta title should be between 50-60 characters"
        })
        score -= 8

    # Meta description checks
    meta_desc = page_data.get("meta_description", "")
    if not meta_desc:
        issues.append({
            "type": "technical",
            "severity": "high",
            "issue": "Meta description is missing",
            "fix": "Add a meta description between 150-160 characters"
        })
        score -= 15
    elif len(meta_desc) < 80:
        issues.append({
            "type": "technical",
            "severity": "medium",
            "issue": f"Meta description too short ({len(meta_desc)} chars)",
            "fix": "Meta description should be between 150-160 characters"
        })
        score -= 8
    elif len(meta_desc) > 160:
        issues.append({
            "type": "technical",
            "severity": "medium",
            "issue": f"Meta description too long ({len(meta_desc)} chars)",
            "fix": "Meta description should be between 150-160 characters"
        })
        score -= 8

    # H1 checks
    h1_tags = page_data.get("h1_tags", [])
    if len(h1_tags) == 0:
        issues.append({
            "type": "structure",
            "severity": "high",
            "issue": "No H1 tag found",
            "fix": "Add exactly one H1 tag describing the main topic"
        })
        score -= 15
    elif len(h1_tags) > 1:
        issues.append({
            "type": "structure",
            "severity": "medium",
            "issue": f"Multiple H1 tags found ({len(h1_tags)})",
            "fix": "Use only one H1 tag per page"
        })
        score -= 8

    # H2 checks
    h2_tags = page_data.get("h2_tags", [])
    if len(h2_tags) == 0:
        issues.append({
            "type": "structure",
            "severity": "low",
            "issue": "No H2 tags found",
            "fix": "Add H2 tags to structure your content into sections"
        })
        score -= 5

    # Image alt text checks
    images_without_alt = page_data.get("images_without_alt", [])
    total_images = page_data.get("total_images", 0)
    if len(images_without_alt) > 0:
        issues.append({
            "type": "technical",
            "severity": "medium",
            "issue": f"{len(images_without_alt)} of {total_images} images missing alt text",
            "fix": "Add descriptive alt text to all images"
        })
        score -= 10

    # Schema markup check
    if not page_data.get("has_schema"):
        issues.append({
            "type": "structure",
            "severity": "medium",
            "issue": "No schema markup found",
            "fix": "Add structured data markup to help Google understand your content"
        })
        score -= 8

    # Mobile viewport check
    if not page_data.get("has_viewport"):
        issues.append({
            "type": "technical",
            "severity": "high",
            "issue": "Mobile viewport meta tag missing",
            "fix": "Add <meta name='viewport' content='width=device-width, initial-scale=1'>"
        })
        score -= 15

    # Internal links check
    if page_data.get("internal_links_count", 0) < 2:
        issues.append({
            "type": "structure",
            "severity": "low",
            "issue": "Very few internal links found",
            "fix": "Add internal links to related pages on your site"
        })
        score -= 5

    score = max(score, 0)

    technical_issues = [i for i in issues if i["type"] == "technical"]
    structure_issues = [i for i in issues if i["type"] == "structure"]

    return {
        "technical_score": score,
        "structure_score": score,
        "issues": issues,
        "technical_issues": technical_issues,
        "structure_issues": structure_issues
    }