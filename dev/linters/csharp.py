import re
from typing import List, Optional, Set
from warnings import warn

from dev.linters.base import BaseLinter
from dev.linters.utils import (
    get_linter_program,
    two_phase_lint,
    validate_character_limit,
)

_LINTER_PROGRAM = "csharpier"
_UNFORMATTED_PATTERN = re.compile(r"^Error (?P<path>.+) - Was not formatted\.$")
_SYNTAX_ERROR_PATTERN = re.compile(
    r"^Error (?P<path>.+) - Was not formatted due to syntax errors\.$"
)


def _match_path(pattern: "re.Pattern[str]", line: str) -> Optional[str]:
    match = pattern.match(line.rstrip("\r"))
    return match.group("path") if match is not None else None


class CSharpLinter(BaseLinter):
    @staticmethod
    def _get_comment() -> str:
        return "//"

    @classmethod
    def _validate(
        cls, file: str, line_length: int, line: str, line_number: int
    ) -> bool:
        return validate_character_limit(file, line, line_number, line_length)

    @classmethod
    def _format(cls, files: List[str], line_length: int, validate: bool) -> Set[str]:
        if line_length != cls.get_width():
            warn("C# linter does not support setting line width.")

        program = get_linter_program(_LINTER_PROGRAM)

        def generate_command(verify: bool, target_files: List[str]) -> List[str]:
            arguments = (
                ["check"] if verify else ["format", "--no-cache", "--skip-validation"]
            )
            return [program, *arguments, *target_files]

        return two_phase_lint(
            files,
            validate,
            generate_command,
            lambda line: _match_path(_SYNTAX_ERROR_PATTERN, line),
            lambda line: _match_path(_UNFORMATTED_PATTERN, line),
            formatted_output="stderr",
        )

    @staticmethod
    def get_install() -> str:
        return "dotnet tool install -g csharpier"

    @staticmethod
    def get_extensions() -> List[str]:
        return [".cs"]

    @staticmethod
    def get_width() -> int:
        return 100
