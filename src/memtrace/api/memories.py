from fastapi import APIRouter, Request

from memtrace.api.schemas import MemoriesReceive, MemoryResponse

router = APIRouter(
    prefix="/memories",
    tags=["memories"],
)


@router.post("", response_model=MemoryResponse)
async def create_memory(
    request: Request,
    receive: MemoriesReceive,
) -> MemoryResponse:
    return MemoryResponse(
        status="ok",
        user_id=receive.user_id,
        content=receive.content,
        importance=receive.importance,
        request_id=request.state.request_id,
    )
