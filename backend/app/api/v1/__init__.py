from fastapi import APIRouter

from app.api.v1 import auth, tasks, developers, matching, pilots, keys, notifications

router = APIRouter()
router.include_router(auth.router, tags=["auth"])
router.include_router(tasks.router, tags=["tasks"])
router.include_router(developers.router, tags=["developers"])
router.include_router(matching.router, tags=["matching"])
router.include_router(pilots.router, tags=["pilots"])
router.include_router(keys.router, tags=["keys"])
router.include_router(notifications.router, tags=["notifications"])
