from collections.abc import Mapping


class ApiError(Exception):
    def __init__(self, status_code: int, code: str, detail: str):
        self.status_code = status_code
        self.code = code
        self.detail = detail
        super().__init__(detail)


def error_body(code: str, detail: str, **extra: object) -> Mapping[str, object]:
    return {"detail": detail, "code": code, **extra}
