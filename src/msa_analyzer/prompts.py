"""Prompt builders for MSA analysis tools."""

from .constants import (
    COMPLIANCE_REQUIREMENTS,
    MARKET_STANDARDS,
    MSA_CLAUSE_CATEGORIES,
    ClauseCategory,
)


def build_analysis_prompt(
    contract_text: str,
    contract_value: int | None,
    party_role: str,
) -> str:
    """Build prompt for full MSA analysis."""
    categories = "\n".join(
        f"- {cat['name']}: {cat['description']}"
        for cat in MSA_CLAUSE_CATEGORIES.values()
    )

    value_line = f"CONTRACT VALUE: ${contract_value:,} annually" if contract_value else ""

    return f"""You are a senior contracts attorney analyzing a Master Service Agreement. Review the following MSA from the perspective of the {party_role}.

CONTRACT TEXT:
{contract_text}

{value_line}

Analyze this MSA across the following categories:
{categories}

For each category found in the contract:
1. Summarize the key provisions
2. Identify specific risk factors and concerns
3. Rate the terms as Favorable / Market / Unfavorable from the {party_role}'s perspective
4. Flag any missing provisions that should be added
5. Provide specific recommendations

Format your response with clear headers for each category. Highlight any "red flag" provisions that require immediate attention.

At the end, provide:
- Executive Summary (2-3 sentences)
- Top 5 Negotiation Priorities
- Overall Risk Rating (Low/Medium/High)"""


def build_clause_analysis_prompt(
    clause_text: str,
    category: ClauseCategory,
    contract_value: int | None,
    party_role: str,
) -> str:
    """Build prompt for specific clause analysis."""
    risk_factors = "\n".join(f"- {r}" for r in category["risk_factors"])
    value_line = f"CONTRACT CONTEXT: ${contract_value:,} annual value" if contract_value else ""

    return f"""You are a senior contracts attorney performing detailed analysis of a {category['name']} clause.

CLAUSE TEXT:
{clause_text}

{value_line}
ANALYZING FROM: {party_role} perspective

KNOWN RISK FACTORS TO CHECK:
{risk_factors}

Provide detailed analysis including:

1. **Clause Summary**: Plain-language explanation of what this clause does

2. **Risk Analysis**:
   - Identify which risk factors are present
   - Explain the practical implications of each
   - Rate overall risk: Low / Medium / High / Critical

3. **Market Comparison**: How does this compare to typical market terms?

4. **Gap Analysis**: What's missing that should be included?

5. **Specific Concerns**: List any provisions that are particularly problematic

6. **Recommendations**: Prioritized list of changes to request

7. **Fallback Positions**: If the other party pushes back, what's acceptable?"""


def build_market_comparison_prompt(
    clause_text: str,
    category: ClauseCategory,
    clause_type: str,
    industry_context: str | None,
) -> str:
    """Build prompt for market comparison."""
    market_standard = MARKET_STANDARDS.get(clause_type)

    market_context = ""
    if market_standard:
        market_context = f"""
MARKET BENCHMARKS:
- Favorable: {market_standard['favorable']}
- Market Standard: {market_standard['market']}
- Unfavorable: {market_standard['unfavorable']}"""

    industry_line = f"INDUSTRY: {industry_context}" if industry_context else ""

    return f"""You are a contracts attorney comparing a {category['name']} clause against market standards.

CLAUSE TEXT:
{clause_text}

{industry_line}
{market_context}

Analyze this clause against market norms:

1. **Position Assessment**: Is this Favorable / At Market / Below Market / Unfavorable?

2. **Specific Comparisons**:
   - What specific terms are above/below market?
   - How do they differ from standard provisions?

3. **Industry Context**: Are there industry-specific considerations?

4. **Negotiability Assessment**:
   - Which terms are vendors typically willing to negotiate?
   - Which terms are usually firm?

5. **Benchmark Recommendations**: What should you push for to get to "market" or "favorable"?"""


def build_redline_prompt(
    clause_text: str,
    category: ClauseCategory,
    party_role: str,
    aggressiveness: str,
) -> str:
    """Build prompt for redline suggestions."""
    aggressiveness_guide = {
        "conservative": "Make minimal changes that address the most critical issues only",
        "balanced": "Propose reasonable modifications that improve your position while remaining fair",
        "aggressive": "Push for maximum favorable terms, may require negotiation to reach middle ground",
    }

    return f"""You are a contracts attorney generating redline suggestions for a {category['name']} clause.

ORIGINAL CLAUSE:
{clause_text}

ROLE: {party_role}
APPROACH: {aggressiveness} - {aggressiveness_guide[aggressiveness]}

Generate redline suggestions:

1. **Revised Clause**: Provide the full revised clause text with your recommended changes. Use [ADDED: text] for additions and [DELETED: text] for deletions.

2. **Change Summary**: List each change and why it matters

3. **Priority Ranking**: Which changes are most important to preserve?

4. **Rationale**: For each significant change, provide a brief explanation you can share with the other party

5. **Alternative Language**: If the other party rejects your first proposal, provide fallback language

6. **Non-Negotiables**: Which changes are critical vs. nice-to-have?"""


def build_extraction_prompt(contract_text: str, output_format: str) -> str:
    """Build prompt for key terms extraction."""
    format_instructions = {
        "summary": "Provide a narrative summary of key terms, organized by category. Highlight anything unusual or noteworthy.",
        "term_sheet": """Extract terms into a structured term sheet format:
- Term/Provision | Contract Language | Notes/Concerns
Format as a table covering: parties, term, fees, liability cap, termination rights, SLAs, data handling, IP ownership, governing law""",
        "checklist": """Create a contract review checklist:
- [ ] Item to verify | Status (Present/Missing/Concerning) | Notes
Cover all critical provisions that should be in an MSA""",
    }

    return f"""You are a contracts attorney extracting key terms from a Master Service Agreement.

CONTRACT TEXT:
{contract_text}

OUTPUT FORMAT: {output_format}
{format_instructions[output_format]}

Extract and organize the following:

**Commercial Terms:**
- Parties and effective date
- Contract term and renewal
- Pricing and payment terms
- Service scope

**Risk Allocation:**
- Indemnification obligations
- Limitation of liability (cap amount and exclusions)
- Insurance requirements

**Operational Terms:**
- Service levels and remedies
- Support obligations
- Change management

**Legal Terms:**
- Governing law and venue
- Dispute resolution
- Termination rights
- Assignment restrictions

**Data & IP:**
- Data protection obligations
- Confidentiality terms
- IP ownership
- Audit rights"""


def build_risk_assessment_prompt(
    contract_text: str,
    party_role: str,
    risk_tolerance: str,
) -> str:
    """Build prompt for risk assessment."""
    tolerance_guide = {
        "low": "Flag any deviation from strongly protective terms as a concern",
        "medium": "Focus on material risks that could significantly impact the business",
        "high": "Only flag critical risks that could cause substantial harm",
    }

    return f"""You are a contracts attorney performing risk assessment on a Master Service Agreement.

CONTRACT TEXT:
{contract_text}

ROLE: {party_role}
RISK TOLERANCE: {risk_tolerance} - {tolerance_guide[risk_tolerance]}

Generate a Risk Assessment Scorecard:

**CRITICAL RISKS** (Must address before signing)
- List provisions that pose unacceptable risk
- Explain potential impact
- Suggest mitigation

**HIGH RISKS** (Should negotiate)
- List significant concerns
- Explain business impact
- Suggest alternatives

**MEDIUM RISKS** (Consider negotiating)
- List moderate concerns
- Explain implications
- Note if worth spending negotiating capital

**LOW RISKS** (Acceptable)
- Note provisions that are suboptimal but acceptable
- Explain why they're acceptable

**MISSING PROVISIONS** (Should add)
- List important terms not in the contract
- Explain why they matter

**OVERALL RISK SCORE**: [Low / Medium / High / Unacceptable]

**EXECUTIVE SUMMARY**: 2-3 sentence summary for stakeholders

**SIGN/NO-SIGN RECOMMENDATION**: Based on the risk profile"""


def build_compliance_check_prompt(
    contract_text: str,
    frameworks: list[str],
) -> str:
    """Build prompt for compliance check."""
    requirements_text = "\n\n".join(
        f"**{framework}:**\n" + "\n".join(f"- {req}" for req in COMPLIANCE_REQUIREMENTS.get(framework, []))
        for framework in frameworks
    )

    return f"""You are a contracts attorney checking MSA compliance with regulatory frameworks.

CONTRACT TEXT:
{contract_text}

COMPLIANCE FRAMEWORKS TO CHECK:
{", ".join(frameworks)}

REQUIRED PROVISIONS BY FRAMEWORK:
{requirements_text}

For each framework, provide:

1. **Compliance Status**: Compliant / Partially Compliant / Non-Compliant / Not Addressed

2. **Gap Analysis**:
   - What required provisions are present?
   - What required provisions are missing?
   - What provisions are inadequate?

3. **Specific Findings**:
   - Quote relevant contract language
   - Identify deficiencies

4. **Remediation Requirements**:
   - What must be added to achieve compliance?
   - Suggested contract language

5. **Risk Assessment**:
   - Regulatory exposure from gaps
   - Enforcement/audit risk

**OVERALL COMPLIANCE SUMMARY TABLE:**
| Framework | Status | Critical Gaps | Risk Level |"""


def build_negotiation_playbook_prompt(
    clause_text: str,
    category: ClauseCategory,
    party_role: str,
    priority: str,
    leverage: str,
) -> str:
    """Build prompt for negotiation playbook."""
    walk_away = "this is a deal-breaker" if priority == "must_have" else "you would accept as-is"

    return f"""You are a senior contracts attorney preparing negotiation strategy for a {category['name']} clause.

CURRENT CLAUSE:
{clause_text}

YOUR ROLE: {party_role}
PRIORITY: {priority}
YOUR LEVERAGE: {leverage}

Generate a Negotiation Playbook:

**1. OPENING POSITION**
- What to ask for initially
- Specific language to propose
- Justification talking points

**2. ANTICIPATED PUSHBACK**
- Likely objections from the other party
- Counter-arguments to each objection

**3. FALLBACK POSITIONS**
- First fallback if opening rejected
- Second fallback (minimum acceptable)
- Walk-away point (if {walk_away})

**4. TRADE-OFFS**
- What can you give to get movement here?
- Related clauses to package together

**5. TALKING POINTS**
- Business justification (not just legal)
- Industry standard arguments
- Risk-based arguments

**6. ESCALATION STRATEGY**
- When to escalate to business stakeholders
- How to frame for executive discussion

**7. DOCUMENTATION**
- What to capture in negotiation notes
- Email language for key positions"""
