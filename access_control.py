"""Role access policy for indexed document sources."""

from pathlib import Path

HR_ONLY_FILES = frozenset(
    {
        "company_data.xlsx",
        "hr_salary_policy.pdf",
        "hr_employee_records.pdf",
    }
)


def allowed_roles_for_source(source: str) -> list[str]:
    """Return roles allowed to retrieve a document source."""
    if Path(source).name.casefold() in HR_ONLY_FILES:
        return ["HR", "Admin"]
    return ["HR", "Admin", "Employee"]
