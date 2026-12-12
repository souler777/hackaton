"""In-process queue: one review at a time (the server has 1 CPU). Restart-safe for GitHub reviews."""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app import models as m
from app.core import clock
from app.services.code_review import pipeline

log = logging.getLogger("app.code_review")
FINAL = ("done", "failed")


@dataclass
class Job:
    review_id: str
    github_url: str | None
    upload: bytes | None
    upload_name: str


class ReviewQueue:
    def __init__(self, maker: async_sessionmaker[AsyncSession]):
        self.maker = maker
        self.queue: asyncio.Queue[Job] = asyncio.Queue()
        self.task: asyncio.Task | None = None

    async def start(self) -> None:
        async with self.maker() as s:
            res = await s.execute(select(m.CodeReview).where(m.CodeReview.status.not_in(FINAL)).order_by(m.CodeReview.created_at))
            for r in res.scalars():
                if r.source == "github" and r.repo_url:
                    r.status, r.stage, r.progress = "queued", "В очереди", 0
                    self.queue.put_nowait(Job(r.id, r.repo_url, None, r.name))
                else:
                    r.status, r.stage, r.error_code = "failed", "Ошибка", "interrupted"
                    r.error, r.finished_at = "Сервер перезапустился во время проверки. Загрузите архив ещё раз.", clock.now()
            await s.commit()
        self.task = asyncio.create_task(self._loop())

    async def stop(self) -> None:
        if self.task:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass

    def put(self, job: Job) -> int:
        self.queue.put_nowait(job)
        return self.queue.qsize()

    async def _loop(self) -> None:
        while True:
            job = await self.queue.get()
            try:
                await pipeline.run(self.maker, job.review_id, job.github_url, job.upload, job.upload_name)
            except Exception:  # pipeline already records failures; keep the worker alive
                log.exception("worker error on %s", job.review_id)
            finally:
                self.queue.task_done()
