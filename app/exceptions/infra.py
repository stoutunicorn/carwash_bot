from __future__ import annotations


class InfraError(Exception):
    pass


class DBError(InfraError):
    pass


class TelegramAPIError(InfraError):
    pass
