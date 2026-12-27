import functools
from collections.abc import Callable, Sequence
from typing import Any, TypeVar, overload

from aiogram.dispatcher.event.bases import (
    MiddlewareEventType,
    MiddlewareType,
    NextMiddlewareType,
)
from aiogram.dispatcher.event.handler import CallbackType
from aiogram.types import TelegramObject

M = TypeVar("M", bound=MiddlewareType[Any])


class MiddlewareManager(Sequence[MiddlewareType[TelegramObject]]):
    def __init__(self) -> None:
        self._middlewares: list[MiddlewareType[TelegramObject]] = []

    def register(
        self,
        middleware: M,
    ) -> M:
        self._middlewares.append(middleware)
        return middleware

    def unregister(self, middleware: MiddlewareType[Any]) -> None:
        self._middlewares.remove(middleware)

    @overload
    def __call__(self, middleware: None = None) -> Callable[[M], M]:
        pass

    @overload
    def __call__(self, middleware: M) -> M:
        pass

    def __call__(self, middleware: M | None = None) -> Callable[[M], M] | M:
        if middleware is None:
            return self.register
        return self.register(middleware)

    @overload
    def __getitem__(self, item: int) -> MiddlewareType[TelegramObject]:
        pass

    @overload
    def __getitem__(self, item: slice) -> Sequence[MiddlewareType[TelegramObject]]:
        pass

    def __getitem__(
        self,
        item: int | slice,
    ) -> MiddlewareType[TelegramObject] | Sequence[MiddlewareType[TelegramObject]]:
        return self._middlewares[item]

    def __len__(self) -> int:
        return len(self._middlewares)

    @staticmethod
    def wrap_middlewares(
        middlewares: Sequence[MiddlewareType[MiddlewareEventType]],
        handler: CallbackType,
    ) -> NextMiddlewareType[MiddlewareEventType]:
        @functools.wraps(handler)
        def handler_wrapper(event: TelegramObject, kwargs: dict[str, Any]) -> Any:
            return handler(event, **kwargs)

        middleware = handler_wrapper
        for m in reversed(middlewares):
            middleware = functools.partial(m, middleware)  # type: ignore[assignment]
        return middleware
