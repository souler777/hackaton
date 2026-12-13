from fastapi import APIRouter

from app.api.v1 import ai, auth, chats, code_reviews, developers, keys, matching, notifications, pilots, role_swaps, tasks, work

router = APIRouter()
router.include_router(auth.router, tags=["auth"])
router.include_router(tasks.router, tags=["tasks"])
router.include_router(code_reviews.router, tags=["code-reviews"])
router.include_router(developers.router, tags=["developers"])
router.include_router(matching.router, tags=["matching"])
router.include_router(role_swaps.router, tags=["role-swaps"])
router.include_router(pilots.router, tags=["pilots"])
router.include_router(chats.router, tags=["chats"])
router.include_router(work.router, tags=["work"])
router.include_router(keys.router, tags=["keys"])
router.include_router(notifications.router, tags=["notifications"])
router.include_router(ai.router, tags=["ai"])
