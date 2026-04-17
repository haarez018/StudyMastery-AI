# Routes package
from backend.routes.auth import router as auth_router
from backend.routes.documents import router as documents_router
from backend.routes.concepts import router as concepts_router
from backend.routes.interests import router as interests_router
from backend.routes.attempts import router as attempts_router
from backend.routes.problems import router as problems_router
from backend.routes.stories import router as stories_router
from backend.routes.misconceptions import router as misconceptions_router
from backend.routes.assessment import router as assessment_router
from backend.routes.sessions import router as sessions_router
from backend.routes.simulations import router as simulations_router
from backend.routes.adaptive_pathways import router as pathways_router
from backend.routes.career_guidance import router as career_router
from backend.routes.stuck_detection import router as stuck_detection_router
from backend.routes.scheduling import router as scheduling_router
from backend.routes.focus_mode import router as focus_mode_router
from backend.routes.peer_support import router as peer_support_router
from backend.routes.ai_tutor import router as ai_tutor_router
from backend.routes.analytics import router as analytics_router
from backend.routes.motivation import router as motivation_router
from backend.routes.notifications import router as notifications_router
from backend.routes.projects import router as projects_router
from backend.routes.curation import router as curation_router

__all__ = [
    "auth_router", "documents_router", "concepts_router", "interests_router",
    "attempts_router", "problems_router", "stories_router", "misconceptions_router",
    "assessment_router", "sessions_router", "simulations_router", "pathways_router",
    "career_router", "stuck_detection_router", "scheduling_router", "focus_mode_router",
    "peer_support_router", "ai_tutor_router", "analytics_router", "motivation_router",
    "notifications_router", "projects_router", "curation_router",
]
