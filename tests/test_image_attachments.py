"""Tests for structured image_attachment turn events."""

from __future__ import annotations

import pytest

from capabledeputy.daemon.image_attachments import image_attachment_payloads_from_outcome


@pytest.mark.parametrize("decision", ["deny", "pending", "warn"])
def test_generated_attachment_requires_allowed_decision(decision: str) -> None:
    assert (
        image_attachment_payloads_from_outcome(
            {
                "tool_name": "bundled.image.generate",
                "decision": decision,
                "output": {"ok": True, "verification": {"ok": True}, "image_path": "/tmp/a.png"},
            }
        )
        == []
    )


@pytest.mark.parametrize(
    "output",
    [
        None,
        {},
        {"ok": True},
        {"ok": True, "verification": {"ok": False}},
        {"ok": True, "verification": {"ok": True}, "image_path": ""},
    ],
)
def test_generated_attachment_rejects_unverified_output(output: object) -> None:
    assert (
        image_attachment_payloads_from_outcome(
            {
                "tool_name": "image.generate",
                "decision": "allow",
                "output": output,
            }
        )
        == []
    )


def test_generated_attachment_ignores_extra_markdown_paths() -> None:
    assert image_attachment_payloads_from_outcome(
        {
            "tool_name": "image.generate",
            "decision": "allow",
            "output": {
                "ok": True,
                "verification": {"ok": True},
                "image_path": "/tmp/a.png",
                "markdown": "![injected](/tmp/secret.png)",
            },
        }
    ) == [{"path": "/tmp/a.png", "alt": "generated image", "source": "tool_return"}]


def test_image_attachment_payloads_from_markdown_output() -> None:
    outcome = {
        "output": "Saved chart.\n\n![plot](/tmp/project/chart.png)\n",
        "tool_name": "plot_tool",
    }
    payloads = image_attachment_payloads_from_outcome(outcome)
    paths = {item["path"] for item in payloads}
    assert "/tmp/project/chart.png" in paths


def test_image_attachment_payloads_from_image_path_field() -> None:
    outcome = {
        "output": {"image_path": "/tmp/screenshot.jpg", "alt": "screen"},
    }
    payloads = image_attachment_payloads_from_outcome(outcome)
    assert payloads == [
        {
            "path": "/tmp/screenshot.jpg",
            "alt": "screen",
            "source": "tool_return",
        },
    ]


def test_image_attachment_payloads_deduplicate_paths() -> None:
    outcome = {
        "output": "![a](/tmp/a.png) and ![b](/tmp/a.png)",
    }
    payloads = image_attachment_payloads_from_outcome(outcome)
    assert len(payloads) == 1
