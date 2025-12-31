"""
Extended Pydantic models for admin policy management
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class PolicyMetadata(BaseModel):
    name: str = Field(..., description="Policy name")
    category: str = Field(..., description="Policy category (e.g., Procurement, HR)")
    version: str = Field(..., description="Policy version")
    effective_date: str = Field(..., description="Effective date (ISO format)")
    tags: List[str] = Field(default_factory=list, description="Policy tags")
    description: Optional[str] = Field(None, description="Policy description")


class PolicyIngestResponse(BaseModel):
    policy_id: str
    status: Literal["Success", "Error"]
    message: str
    details: Dict[str, any] = Field(default_factory=dict)


class PolicyListItem(BaseModel):
    policy_id: str
    name: str
    category: str
    version: str
    effective_date: str
    status: Literal["Active", "Inactive", "Archived"]
    chunks_count: int
    created_at: str
    last_used: Optional[str] = None
    usage_count: int = 0


class PolicyListResponse(BaseModel):
    total: int
    policies: List[PolicyListItem]


class ChunkPreview(BaseModel):
    chunk_id: str
    content: str
    page_number: Optional[int] = None
    token_count: int


class PolicyStatistics(BaseModel):
    total_chunks: int
    average_chunk_size: int
    total_tokens: int


class PolicyDetailResponse(BaseModel):
    policy_id: str
    name: str
    metadata: PolicyMetadata
    statistics: PolicyStatistics
    sample_chunks: List[ChunkPreview]
