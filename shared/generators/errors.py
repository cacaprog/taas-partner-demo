class InputValidationError(Exception):
    def __init__(self, message: str, missing_file: str | None = None):
        super().__init__(message)
        self.missing_file = missing_file


class GateDependencyError(Exception):
    def __init__(self, message: str, gate: str | None = None, check: str | None = None):
        super().__init__(message)
        self.gate = gate
        self.check = check


class OutputValidationError(Exception):
    def __init__(self, message: str, violations: list[str] | None = None):
        super().__init__(message)
        self.violations = violations or []
