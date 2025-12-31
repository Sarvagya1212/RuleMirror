"""
RAG Engine Module for RuleMirror
Handles LLM interactions and prompt engineering for legal compliance auditing
Now using Mistral Small 3 for enhanced legal reasoning
"""

import os
import json
import re
from typing import List, Dict, Any
from dotenv import load_dotenv
from langchain_mistralai import ChatMistralAI
from langchain_core.documents import Document
from backend.vector_store import get_db
from backend.prompts import (
    get_audit_prompt,
    get_severity_prompt,
    SENIOR_LEGAL_OFFICER_PERSONA
)

# Load environment variables
load_dotenv()


def retrieve_context(query_text: str, k: int = 3) -> List[Document]:
    """
    Retrieve relevant context from the vector database.
    
    Args:
        query_text: The text to search for similar documents
        k: Number of top matches to return (default: 3)
        
    Returns:
        List[Document]: Top k matching documents from the database
        
    Raises:
        Exception: If database is not initialized or query fails
    """
    try:
        db = get_db()
        results = db.similarity_search(query_text, k=k)
        return results
    except Exception as e:
        print(f"Error retrieving context: {str(e)}")
        raise


def audit_clause(clause_text: str, 
                retrieved_context: List[Document],
                strictness_level: str = "Medium") -> Dict[str, Any]:
    """
    Audit a contract clause against retrieved legal context using LLM.
    
    Steps:
    1. Format the audit prompt with clause and context
    2. Send to Gemini 1.5 Flash
    3. Parse JSON response
    4. Handle parsing errors gracefully
    
    Args:
        clause_text: The contract clause to audit
        retrieved_context: List of relevant legal documents from vector DB
        strictness_level: "Low", "Medium", or "High" (default: "Medium")
        
    Returns:
        Dict with keys: is_violation (bool), reason (str), cited_rule (str)
        
    Raises:
        ValueError: If API key is missing
    """
    # Get API key
    mistral_api_key = os.getenv("MISTRAL_API_KEY")
    if not mistral_api_key:
        raise ValueError("MISTRAL_API_KEY not found in environment variables")
    
    # Step 1: Format context from retrieved documents
    context_str = "\n\n---\n\n".join([
        f"Source: {doc.metadata.get('source', 'Unknown')}\n{doc.page_content}"
        for doc in retrieved_context
    ])
    
    if not context_str.strip():
        context_str = "No relevant legal rules found in database."
    
    # Use centralized prompt template
    formatted_prompt = get_audit_prompt(
        persona=SENIOR_LEGAL_OFFICER_PERSONA,
        context_str=context_str,
        query_str=clause_text,
        strictness_level=strictness_level
    )
    
    # Step 2: Initialize LLM and send request
    try:
        # Use Mistral Small 3 - optimized for legal reasoning and JSON output
        llm = ChatMistralAI(
            model="mistral-small-latest",
            mistral_api_key=mistral_api_key,
            temperature=0.1  # Low temperature for consistent legal analysis
        )
        
        response = llm.invoke(formatted_prompt)
        response_text = response.content
        
        # Step 3 & 4: Parse JSON with strict error handling
        try:
            # Remove markdown code blocks if present
            cleaned_response = _clean_json_response(response_text)
            
            # Parse JSON
            parsed_result = json.loads(cleaned_response)
            
            # Validate required fields
            required_fields = ["is_violation", "reason", "cited_rule"]
            for field in required_fields:
                if field not in parsed_result:
                    raise ValueError(f"Missing required field: {field}")
            
            # Ensure is_violation is boolean
            if not isinstance(parsed_result["is_violation"], bool):
                parsed_result["is_violation"] = bool(parsed_result["is_violation"])
            
            return parsed_result
            
        except json.JSONDecodeError as json_err:
            print(f"JSON Parse Error: {str(json_err)}")
            print(f"Raw LLM Response: {response_text}")
            
            # Return safe fallback response
            return {
                "is_violation": False,
                "reason": f"Unable to parse LLM response. Raw output: {response_text[:200]}",
                "cited_rule": "None"
            }
            
        except ValueError as val_err:
            print(f"Validation Error: {str(val_err)}")
            print(f"Parsed JSON: {parsed_result if 'parsed_result' in locals() else 'N/A'}")
            
            # Return safe fallback response
            return {
                "is_violation": False,
                "reason": f"Invalid response structure: {str(val_err)}",
                "cited_rule": "None"
            }
    
    except Exception as e:
        print(f"LLM Invocation Error: {str(e)}")
        
        # Return safe fallback response for any other errors
        return {
            "is_violation": False,
            "reason": f"Error during audit: {str(e)}",
            "cited_rule": "None"
        }


def assess_severity(clause_text: str, 
                   violation_reason: str, 
                   cited_rule: str) -> Dict[str, Any]:
    """
    Assess the severity of a violation.
    
    Args:
        clause_text: The problematic clause
        violation_reason: Why it's a violation
        cited_rule: The rule that was violated
        
    Returns:
        Dict with severity, justification, and recommended action
    """
    mistral_api_key = os.getenv("MISTRAL_API_KEY")
    if not mistral_api_key:
        return {
            "severity": "Medium",
            "severity_justification": "Unable to assess - API key missing",
            "recommended_action": "Review manually"
        }
    
    # Use centralized severity prompt
    formatted_prompt = get_severity_prompt(
        persona=SENIOR_LEGAL_OFFICER_PERSONA,
        clause_text=clause_text,
        violation_reason=violation_reason,
        cited_rule=cited_rule
    )
    
    try:
        # Use Mistral Small 3 for severity assessment
        llm = ChatMistralAI(
            model="mistral-small-latest",
            mistral_api_key=mistral_api_key,
            temperature=0.1
        )
        
        response = llm.invoke(formatted_prompt)
        cleaned_response = _clean_json_response(response.content)
        parsed_result = json.loads(cleaned_response)
        
        return parsed_result
        
    except Exception as e:
        print(f"Severity assessment error: {str(e)}")
        return {
            "severity": "Medium",
            "severity_justification": "Error during assessment",
            "recommended_action": "Review manually"
        }


def _clean_json_response(response_text: str) -> str:
    """
    Clean LLM response to extract valid JSON.
    Removes markdown code blocks and extra whitespace.
    
    Args:
        response_text: Raw text from LLM
        
    Returns:
        Cleaned JSON string
    """
    # Remove markdown code blocks (```json ... ``` or ``` ... ```)
    cleaned = re.sub(r'```json\s*', '', response_text)
    cleaned = re.sub(r'```\s*', '', cleaned)
    
    # Remove leading/trailing whitespace
    cleaned = cleaned.strip()
    
    # Try to find JSON object if there's extra text
    json_match = re.search(r'\{.*\}', cleaned, re.DOTALL)
    if json_match:
        cleaned = json_match.group(0)
    
    return cleaned


def batch_audit_clauses(clause_list: List[str], 
                       strictness_level: str = "Medium") -> List[Dict[str, Any]]:
    """
    Audit multiple clauses in batch.
    
    Args:
        clause_list: List of contract clauses to audit
        strictness_level: "Low", "Medium", or "High"
        
    Returns:
        List of audit results (one per clause)
    """
    results = []
    
    for clause in clause_list:
        try:
            context = retrieve_context(clause)
            result = audit_clause(clause, context, strictness_level)
            results.append(result)
        except Exception as e:
            print(f"Error auditing clause: {str(e)}")
            results.append({
                "is_violation": False,
                "reason": f"Error during audit: {str(e)}",
                "cited_rule": "None"
            })
    
    return results