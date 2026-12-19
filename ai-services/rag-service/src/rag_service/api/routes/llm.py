import logging

from fastapi import APIRouter, HTTPException

from rag_service.schemas.llm_generation import (
    LLMGenerationRequest,
    LLMGenerationResponse,
)
from rag_service.services.llm_service import llm_service

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/llm",
    tags=["LLM"],
)


@router.post(
    "/generate",
    response_model=LLMGenerationResponse,
)
def generate_text(request: LLMGenerationRequest):
    try:
        answer = llm_service.generate(
            system_prompt=request.system_prompt,
            user_prompt=request.user_prompt,
        )
        return LLMGenerationResponse(answer=answer)

    except Exception as exc:
        logger.exception("Generic LLM generation failed")
        raise HTTPException(
            status_code=502,
            detail="Unable to generate an LLM response.",
        ) from exc
