from core.authentication.own import BearerTransportOwn
from core.config import settings

bearer_transport = BearerTransportOwn(
    tokenUrl=settings.routers.api.v1.prefixes.bearer_transport,
)
