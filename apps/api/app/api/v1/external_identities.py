from app.api.v1.common import build_list_router
from app.models.entities import ExternalIdentity

router = build_list_router('external_identities', ExternalIdentity)
