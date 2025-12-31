"""
Prompt Templates for RuleMirror
Centralized prompt engineering for legal compliance auditing
"""

# Persona Definition
SENIOR_LEGAL_OFFICER_PERSONA = """You are a Senior Legal Compliance Officer with 15+ years of experience in contract law and regulatory compliance."""


def get_audit_prompt(persona: str, context_str: str, query_str: str, strictness_level: str = "Medium") -> str:
    """
    Generate the audit prompt for clause analysis.
    
    Args:
        persona: The AI persona/role description
        context_str: Retrieved policy context
        query_str: The contract clause to audit
        strictness_level: "Low", "Medium", or "High"
        
    Returns:
        Formatted prompt string
    """
    strictness_guidance = {
        "Low": "Only flag clear, unambiguous violations of explicit policy requirements.",
        "Medium": "Flag violations and notable deviations from policy. Consider ambiguous language.",
        "High": "Flag any potential issues, ambiguities, or deviations from best practices."
    }
    
    guidance = strictness_guidance.get(strictness_level, strictness_guidance["Medium"])
    
    prompt = f"""{persona}

STRICTNESS LEVEL: {strictness_level}
GUIDANCE: {guidance}

CONTEXT (THE RULES):
{context_str}

USER DRAFT (THE CONTRACT CLAUSE):
{query_str}

TASK:
Analyze if the USER DRAFT violates the CONTEXT based on the strictness level.

OUTPUT FORMAT (Return valid JSON only, no markdown formatting):
{{
 "is_violation": boolean,
 "reason": "concise explanation",
 "cited_rule": "exact quote from context, or 'None' if no violation"
}}
"""
    return prompt


def get_severity_prompt(persona: str, clause_text: str, violation_reason: str, cited_rule: str) -> str:
    """
    Generate the severity assessment prompt.
    
    Args:
        persona: The AI persona/role description
        clause_text: The problematic clause
        violation_reason: Why it's a violation
        cited_rule: The rule that was violated
        
    Returns:
        Formatted prompt string
    """
    prompt = f"""{persona}

CLAUSE TEXT:
{clause_text}

VIOLATION REASON:
{violation_reason}

CITED RULE:
{cited_rule}

TASK:
Assess the severity of this violation based on:
- High: Critical legal/financial risk, regulatory violations, direct contradictions
- Medium: Notable compliance issues, missing recommended clauses, ambiguous terms
- Low: Minor deviations, style issues, optional improvements

OUTPUT FORMAT (Return valid JSON only, no markdown formatting):
{{
 "severity": "High" | "Medium" | "Low",
 "severity_justification": "brief explanation",
 "recommended_action": "what should be done"
}}
"""
    return prompt