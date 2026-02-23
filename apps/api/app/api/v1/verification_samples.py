from app.api.v1.common import build_list_router
from app.models.entities import VerificationSample

router = build_list_router('verification_samples', VerificationSample)
