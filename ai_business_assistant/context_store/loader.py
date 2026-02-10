import json
import os

CONTEXT_FILE = os.path.join(os.path.dirname(__file__), "company_context.json")


def load_full_context() -> dict:
    """Load the entire company context from JSON."""
    with open(CONTEXT_FILE, "r") as f:
        return json.load(f)


def load_section(section_name: str) -> dict | str | None:
    """Load a specific section from the company context.

    Valid sections: company, branding, operating_standards, proposals,
    reports, strategy, technical_preferences, templates, sops,
    audience_defaults, sample_user
    """
    context = load_full_context()
    return context.get(section_name)


def update_context(section_name: str, data: dict) -> None:
    """Update a specific section of the company context and save."""
    context = load_full_context()
    context[section_name] = data
    with open(CONTEXT_FILE, "w") as f:
        json.dump(context, f, indent=2)


def update_full_context(data: dict) -> None:
    """Overwrite the entire company context and save."""
    with open(CONTEXT_FILE, "w") as f:
        json.dump(data, f, indent=2)


def get_output_template(output_type: str) -> list[str]:
    """Return the default section structure for a given output type.

    Args:
        output_type: One of 'proposal', 'report', 'strategy'

    Returns:
        Ordered list of section names.
    """
    # Map output_type to the JSON key (pluralized)
    key_map = {
        "proposal": "proposals",
        "report": "reports",
        "strategy": "strategy",
    }
    context = load_full_context()
    key = key_map.get(output_type, output_type)
    section = context.get(key, {})
    return section.get("default_structure", [])


def get_audience_instructions(audience: str) -> dict:
    """Return audience-specific tone, depth, and length guidelines.

    Args:
        audience: One of 'executive', 'technical', 'sales', 'general'

    Returns:
        Dict with 'description', 'depth', and 'length' keys.
    """
    defaults = load_section("audience_defaults") or {}
    return defaults.get(audience.lower(), defaults.get("general", {}))


def build_system_prompt(
    output_type: str,
    audience: str = "general",
    extra_instructions: str = "",
) -> str:
    """Build a complete system prompt by combining company context,
    output template, and audience instructions.

    Args:
        output_type: One of 'proposal', 'report', 'strategy'
        audience: One of 'executive', 'technical', 'sales', 'general'
        extra_instructions: Any additional instructions to append

    Returns:
        A formatted system prompt string ready for the Claude API.
    """
    context = load_full_context()
    company = context["company"]
    branding = context["branding"]
    standards = context.get("operating_standards", {})
    tech = context.get("technical_preferences", {})
    sections = get_output_template(output_type)
    audience_guide = get_audience_instructions(audience)

    prompt_parts = [
        f"You are an AI business assistant for {company['name']}, "
        f"a {company['industry']} firm.",
        "",
        "== COMPANY BACKGROUND ==",
        f"Overview: {company['overview']}",
        f"Target market: {', '.join(company['target_market'])}",
        f"Target industries: {', '.join(company['target_industries'])}",
        f"Core services: {', '.join(company['core_services'])}",
        "",
        "== BRAND VOICE ==",
        f"Voice: {', '.join(branding['voice'])}",
        f"Writing style: {', '.join(branding['writing_style'])}",
        f"Default tone: {', '.join(branding['default_tone'])}",
        f"Formatting rules: {', '.join(branding['formatting_rules'])}",
        "",
        "== OPERATING STANDARDS ==",
    ]

    # Engagement model
    engagement = standards.get("engagement_model", {})
    for key, value in engagement.items():
        prompt_parts.append(f"  {key.replace('_', ' ').title()}: {value}")

    # Budget sensitivity
    budget = standards.get("budget_sensitivity", [])
    if budget:
        prompt_parts.append(f"Budget notes: {'; '.join(budget)}")

    # Compliance
    compliance = standards.get("compliance", {})
    if compliance:
        prompt_parts.extend(["", "== COMPLIANCE =="])
        for area, rule in compliance.items():
            prompt_parts.append(f"  - {rule}")

    # Technical preferences
    if tech:
        prompt_parts.extend(["", "== TECHNICAL PREFERENCES =="])
        stack = tech.get("stack", {})
        for category, tools in stack.items():
            if isinstance(tools, list):
                prompt_parts.append(f"  {category.replace('_', ' ').title()}: {', '.join(tools)}")
        principles = tech.get("architectural_principles", [])
        if principles:
            prompt_parts.append(f"Architectural principles: {', '.join(principles)}")

    # Output type section structure
    prompt_parts.extend([
        "",
        f"== OUTPUT TYPE: {output_type.upper()} ==",
        "Follow this section structure:",
    ])
    for i, section in enumerate(sections, 1):
        prompt_parts.append(f"  {i}. {section}")

    # Audience instructions
    prompt_parts.extend(["", f"== AUDIENCE: {audience.upper()} =="])
    if isinstance(audience_guide, dict):
        prompt_parts.append(f"Description: {audience_guide.get('description', '')}")
        prompt_parts.append(f"Depth: {audience_guide.get('depth', '')}")
        prompt_parts.append(f"Length: {audience_guide.get('length', '')}")
    else:
        prompt_parts.append(str(audience_guide))

    # Extra instructions
    if extra_instructions:
        prompt_parts.extend([
            "",
            "== ADDITIONAL INSTRUCTIONS ==",
            extra_instructions,
        ])

    prompt_parts.extend([
        "",
        "== GENERAL RULES ==",
        "- Use the search_documents tool to find relevant reference material before generating content.",
        "- Ground your output in real data from the knowledge base when available.",
        "- Follow the section structure exactly. Do not skip sections.",
        "- Output well-formatted markdown with clear headings.",
        "- Be specific and actionable — avoid generic filler content.",
    ])

    return "\n".join(prompt_parts)
