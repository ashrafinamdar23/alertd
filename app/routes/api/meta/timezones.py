# app/routes/api/meta/timezones.py
from fastapi import APIRouter
from functools import lru_cache
from zoneinfo import available_timezones
from app.utils.response import APIResponse

router = APIRouter(prefix="/meta", tags=["Meta"])

@lru_cache(maxsize=1)
def _options():
    return [{"value": tz, "label": tz} for tz in sorted(available_timezones())]

@router.get("/timezones", summary="All IANA timezones", response_model=APIResponse)
async def list_timezones():
    return APIResponse(status="success", msg="Timezones fetched", data=_options())
