"""Emit structured image attachment events from tool outcomes."""

from __future__ import annotations

from typing import Any

from capabledeputy.mcp_server.media_results import iter_image_sources_in_value


def image_attachment_payloads_from_outcome(outcome: dict[str, Any]) -> list[dict[str, str]]:
    """Return wire payloads for ``image_attachment`` turn events."""
    attachments: list[dict[str, str]] = []
    seen: set[str] = set()

    if str(outcome.get("tool_name") or "").endswith("image.generate"):
        output = outcome.get("output")
        if (
            outcome.get("decision") != "allow"
            or not isinstance(output, dict)
            or output.get("ok") is not True
            or not isinstance(output.get("verification"), dict)
            or output["verification"].get("ok") is not True
        ):
            return []
        # Only the single file actually decoded and verified is an attachment.
        source = output.get("image_path")
        if not isinstance(source, str) or not source:
            return []
        return [
            {
                "path": source,
                "alt": str(output.get("alt") or "generated image"),
                "source": "tool_return",
            }
        ]

    for source, alt in iter_image_sources_in_value(outcome):
        normalized = source.strip()
        if not normalized or normalized in seen:
            continue
        seen.add(normalized)
        attachments.append(
            {
                "path": normalized,
                "alt": alt or "image",
                "source": "tool_return",
            },
        )
    return attachments
