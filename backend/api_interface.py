"""
API Interface Module for RuleMirror
The main entry point (Facade) for the frontend to interact with the backend
"""

import re
from typing import Dict, List, Any
from .rag_engine import retrieve_context, audit_clause, assess_severity
from .vector_store import add_document_to_db, get_db


def perform_audit(contract_text: str, strictness_level: str = "Medium") -> Dict[str, Any]:
    """
    Perform a complete compliance audit on a contract.
    This is the main public API for the frontend.
    
    Steps:
    1. Segment contract into logical clauses/paragraphs
    2. For each clause:
       - Retrieve relevant context from vector DB
       - Audit clause against context
       - If violation found, assess severity
    3. Aggregate all issues
    4. Determine overall verdict
    5. Return formatted response matching the spec
    
    Args:
        contract_text: The full draft contract text
        strictness_level: "Low", "Medium", or "High" (default: "Medium")
        
    Returns:
        Dict matching AuditResponse specification:
        {
            "status": "Success" | "Error",
            "overall_verdict": "Compliant" | "Non-Compliant" | "Review Needed",
            "flagged_issues": [
                {
                    "severity": "High" | "Medium" | "Low",
                    "issue_description": str,
                    "citation_text": str,
                    "citation_source": str
                }
            ]
        }
    """
    try:
        # Validate input
        if not contract_text or not contract_text.strip():
            return {
                "status": "Error",
                "overall_verdict": "Review Needed",
                "flagged_issues": [{
                    "severity": "High",
                    "issue_description": "Empty contract text provided",
                    "citation_text": "N/A",
                    "citation_source": "System Validation"
                }]
            }
        
        # Validate strictness level
        valid_strictness = ["Low", "Medium", "High"]
        if strictness_level not in valid_strictness:
            strictness_level = "Medium"
        
        # Step 1: Segment contract into clauses
        clauses = _segment_contract(contract_text)
        
        if not clauses:
            return {
                "status": "Error",
                "overall_verdict": "Review Needed",
                "flagged_issues": [{
                    "severity": "Medium",
                    "issue_description": "Unable to segment contract into clauses",
                    "citation_text": "N/A",
                    "citation_source": "System Processing"
                }]
            }
        
        # Step 2 & 3: Iterate through clauses and audit
        all_issues = []
        
        for idx, clause in enumerate(clauses):
            # Skip very short clauses (likely formatting artifacts)
            if len(clause.strip()) < 20:
                continue
            
            try:
                # Retrieve context
                context = retrieve_context(clause, k=3)
                
                # Audit clause
                audit_result = audit_clause(clause, context, strictness_level)
                
                # If violation found, assess severity and add to issues
                if audit_result.get("is_violation", False):
                    # Assess severity
                    severity_result = assess_severity(
                        clause_text=clause,
                        violation_reason=audit_result.get("reason", "Unknown violation"),
                        cited_rule=audit_result.get("cited_rule", "None")
                    )
                    
                    # Format issue according to spec
                    issue = {
                        "severity": severity_result.get("severity", "Medium"),
                        "issue_description": audit_result.get("reason", "Compliance issue detected"),
                        "citation_text": audit_result.get("cited_rule", "None"),
                        "citation_source": _extract_citation_source(context)
                    }
                    
                    all_issues.append(issue)
                    
            except Exception as e:
                print(f"Error auditing clause {idx + 1}: {str(e)}")
                # Continue processing other clauses
                continue
        
        # Step 4: Determine overall verdict
        overall_verdict = _determine_verdict(all_issues, strictness_level)
        
        # Step 5: Build final response
        response = {
            "status": "Success",
            "overall_verdict": overall_verdict,
            "flagged_issues": all_issues
        }
        
        return response
        
    except Exception as e:
        print(f"Critical error in perform_audit: {str(e)}")
        return {
            "status": "Error",
            "overall_verdict": "Review Needed",
            "flagged_issues": [{
                "severity": "High",
                "issue_description": f"System error during audit: {str(e)}",
                "citation_text": "N/A",
                "citation_source": "System Error"
            }]
        }


def _segment_contract(contract_text: str) -> List[str]:
    """
    Segment contract text into logical clauses/paragraphs.
    
    Strategy:
    1. Split by double newlines (paragraph breaks)
    2. Split by numbered sections (1., 2., 3. or 1.1, 1.2, etc.)
    3. Split by lettered sections (a., b., c. or (a), (b), (c))
    4. Clean and filter empty segments
    
    Args:
        contract_text: The full contract text
        
    Returns:
        List of clause strings
    """
    # Normalize whitespace
    text = contract_text.strip()
    
    # Strategy 1: Split by double newlines (paragraphs)
    clauses = re.split(r'\n\s*\n', text)
    
    # Strategy 2: Further split by numbered sections
    refined_clauses = []
    for clause in clauses:
        # Split by patterns like "1.", "2.", "1.1", etc.
        segments = re.split(r'\n\s*(\d+\.(?:\d+\.)?)\s+', clause)
        
        # Recombine section numbers with their content
        for i in range(len(segments)):
            if segments[i].strip():
                if i > 0 and re.match(r'\d+\.(?:\d+\.)?', segments[i - 1]):
                    # This is content following a section number
                    refined_clauses.append(segments[i - 1] + " " + segments[i])
                elif not re.match(r'\d+\.(?:\d+\.)?', segments[i]):
                    # This is standalone content
                    refined_clauses.append(segments[i])
    
    # Use refined clauses if we got more granular segmentation
    if len(refined_clauses) > len(clauses):
        clauses = refined_clauses
    
    # Clean and filter
    clauses = [clause.strip() for clause in clauses if clause.strip()]
    
    # Remove very short segments (likely headers or artifacts)
    clauses = [clause for clause in clauses if len(clause) > 20]
    
    return clauses


def _extract_citation_source(context_documents: List[Any]) -> str:
    """
    Extract citation source from retrieved documents.
    
    Args:
        context_documents: List of Document objects from vector DB
        
    Returns:
        Formatted citation source string (e.g., "Policy.pdf, Page 3")
    """
    if not context_documents:
        return "No source available"
    
    # Get the most relevant document (first one)
    doc = context_documents[0]
    
    # Extract metadata
    source = doc.metadata.get('source', 'Unknown')
    page = doc.metadata.get('page', None)
    
    # Format citation
    if page is not None:
        return f"{source}, Page {page + 1}"  # +1 because pages are 0-indexed
    else:
        return source


def _determine_verdict(issues: List[Dict[str, Any]], strictness_level: str) -> str:
    """
    Determine overall verdict based on flagged issues and strictness level.
    
    Logic:
    - If no issues: "Compliant"
    - If any High severity: "Non-Compliant"
    - If Medium severity and High strictness: "Non-Compliant"
    - If Medium severity and Medium strictness: "Review Needed"
    - If only Low severity: "Review Needed"
    
    Args:
        issues: List of flagged issues
        strictness_level: "Low", "Medium", or "High"
        
    Returns:
        "Compliant", "Non-Compliant", or "Review Needed"
    """
    if not issues:
        return "Compliant"
    
    # Count issues by severity
    high_count = sum(1 for issue in issues if issue.get("severity") == "High")
    medium_count = sum(1 for issue in issues if issue.get("severity") == "Medium")
    low_count = sum(1 for issue in issues if issue.get("severity") == "Low")
    
    # Any High severity issues = Non-Compliant
    if high_count > 0:
        return "Non-Compliant"
    
    # Medium severity with High strictness = Non-Compliant
    if medium_count > 0 and strictness_level == "High":
        return "Non-Compliant"
    
    # Medium severity with Medium/Low strictness = Review Needed
    if medium_count > 0:
        return "Review Needed"
    
    # Only Low severity = Review Needed
    if low_count > 0:
        return "Review Needed"
    
    # Fallback (shouldn't reach here if issues exist)
    return "Review Needed"


def ingest_document(file_path: str) -> Dict[str, Any]:
    """
    Public API to ingest a legal document into the vector database.
    
    Args:
        file_path: Path to the PDF file
        
    Returns:
        Dict with status and message
    """
    try:
        success = add_document_to_db(file_path)
        
        if success:
            return {
                "status": "Success",
                "message": f"Document successfully ingested: {file_path}"
            }
        else:
            return {
                "status": "Error",
                "message": f"Failed to ingest document: {file_path}"
            }
            
    except FileNotFoundError as e:
        return {
            "status": "Error",
            "message": str(e)
        }
    except Exception as e:
        return {
            "status": "Error",
            "message": f"Error ingesting document: {str(e)}"
        }


def get_database_status() -> Dict[str, Any]:
    """
    Get the status of the vector database.
    
    Returns:
        Dict with database status information
    """
    try:
        db = get_db()
        collection = db._collection
        
        # Get document count
        doc_count = collection.count()
        
        return {
            "status": "Success",
            "database_initialized": True,
            "document_count": doc_count,
            "message": f"Database contains {doc_count} document chunks"
        }
        
    except Exception as e:
        return {
            "status": "Error",
            "database_initialized": False,
            "document_count": 0,
            "message": f"Database error: {str(e)}"
        }