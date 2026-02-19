from __future__ import annotations


class DomainError(Exception):
    pass


class NotFound(DomainError):
    pass


class ValidationError(DomainError):
    pass


class SlotNotAvailable(DomainError):
    pass


class Unauthorized(DomainError):
    pass
