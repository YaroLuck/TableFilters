from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class FilterMetadata:
    name: str
    label: str
    type: str
    required: bool
    multiple: bool
    nullable: bool
    help_text: str
    field_name: str | None
    operators: list[dict[str, Any]]
    options: dict[str, Any] | None = None
    dependencies: list[dict[str, Any]] = field(default_factory=list)
    extensions: dict[str, Any] = field(default_factory=dict)
    extra: dict[str, Any] = field(default_factory=dict)

    def as_dict(self) -> dict[str, Any]:
        data = {
            "name": self.name,
            "label": self.label,
            "type": self.type,
            "required": self.required,
            "multiple": self.multiple,
            "nullable": self.nullable,
            "help_text": self.help_text,
            "field_name": self.field_name,
            "operators": self.operators,
            "options": self.options,
            "dependencies": self.dependencies,
            "extensions": self.extensions,
        }
        if self.extra:
            data["extra"] = self.extra
        return data
