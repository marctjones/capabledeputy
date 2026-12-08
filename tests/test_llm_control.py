from __future__ import annotations

import os
from pathlib import Path

import pytest

from capabledeputy.app import App
from capabledeputy.daemon import llm_control
from capabledeputy.daemon.llm_control import (
    build_planner,
    key_is_configured,
    normalize_api_key,
    save_api_key,
    swap_planner,
)
from capabledeputy.daemon.settings_handlers import make_settings_handlers
from capabledeputy.daemon.verbose_log import _summarize_params
from capabledeputy.llm.factory import make_client_for_model
from capabledeputy.llm.fake import FakeLLMClient

KEY = "sk-ant-test-0000"


@pytest.fixture
def isolated(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    key_path = tmp_path / "anthropic" / "api.key"
    monkeypatch.setattr(llm_control, "USER_CONFIG_KEY_PATH", key_path)
    # A private environ that also redirects the config dir, so nothing a test
    # sets can leak into later tests or touch the real ~/.config.
    monkeypatch.setattr(os, "environ", {"XDG_CONFIG_HOME": str(tmp_path / "xdg")})
    return key_path


def _app(tmp_path: Path) -> App:
    return App(state_db_path=tmp_path / "state.db", audit_log_path=tmp_path / "audit.jsonl")


def test_normalize_api_key_validates() -> None:
    assert normalize_api_key(f"  {KEY}\n") == KEY
    for bad in ("", "   ", None, 7, "sk-ant-has space", "not-a-key"):
        with pytest.raises(ValueError, match="api_key must"):
            normalize_api_key(bad)


def test_save_api_key_writes_private_file_and_env(
    isolated: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert key_is_configured() is False
    save_api_key(KEY)
    assert isolated.read_text(encoding="utf-8") == KEY + "\n"
    assert isolated.stat().st_mode & 0o777 == 0o600
    assert isolated.parent.stat().st_mode & 0o777 == 0o700
    assert os.environ["ANTHROPIC_API_KEY"] == KEY
    assert key_is_configured() is True
    del os.environ["ANTHROPIC_API_KEY"]
    assert key_is_configured() is True  # file alone is enough
    isolated.write_text("  \n", encoding="utf-8")
    assert key_is_configured() is False


def test_save_api_key_cleans_up_on_failure(isolated: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def boom(src: object, dst: object) -> None:
        raise OSError("disk full")

    monkeypatch.setattr(llm_control.os, "replace", boom)
    with pytest.raises(OSError, match="disk full"):
        save_api_key(KEY)
    assert list(isolated.parent.iterdir()) == []
    assert "ANTHROPIC_API_KEY" not in os.environ


def test_build_planner_loads_the_saved_key_for_api_models(isolated: Path) -> None:
    isolated.parent.mkdir(parents=True)
    isolated.write_text(KEY + "\n", encoding="utf-8")
    assert "ANTHROPIC_API_KEY" not in os.environ
    build_planner("claude-sonnet-5-5")
    assert os.environ["ANTHROPIC_API_KEY"] == KEY


def test_build_planner_picks_api_or_local() -> None:
    assert type(build_planner("claude-sonnet-5-5")).__name__ == "LiteLLMClient"
    assert type(make_client_for_model("claude-haiku-4-5")).__name__ == "LiteLLMClient"
    assert build_planner("") is not None


def test_swap_planner_replaces_shared_extractor(tmp_path: Path) -> None:
    app = _app(tmp_path)
    old, new = FakeLLMClient([]), FakeLLMClient([])
    app.llm_client = app.quarantined_llm = old
    swap_planner(app, new)
    assert app.llm_client is new and app.quarantined_llm is new and app.model_pool is None

    separate = FakeLLMClient([])
    app.quarantined_llm = separate
    swap_planner(app, FakeLLMClient([]))
    assert app.quarantined_llm is separate

    app.quarantined_llm = None
    swap_planner(app, new)
    assert app.quarantined_llm is new


async def test_settings_update_hot_swaps_planner(isolated: Path, tmp_path: Path) -> None:
    app = _app(tmp_path)
    handlers = make_settings_handlers(app)

    result = await handlers["settings.update"]({"settings": {"llm_model": "claude-sonnet-5-5"}})
    assert result["changed"] == ["llm_model"]
    assert type(app.llm_client).__name__ == "LiteLLMClient"

    swapped = app.llm_client
    await handlers["settings.update"]({"settings": {"llm_model": "claude-sonnet-5-5"}})
    assert app.llm_client is swapped  # unchanged model is not rebuilt


async def test_settings_update_rejects_bad_model_before_saving(
    isolated: Path, tmp_path: Path
) -> None:
    app = _app(tmp_path)
    handlers = make_settings_handlers(app)
    before = app.llm_client
    with pytest.raises(ValueError, match="MLX model spec"):
        await handlers["settings.update"]({"settings": {"llm_model": "mlx/"}})
    assert app.llm_client is before
    assert (await handlers["settings.get"]({}))["settings"]["llm_model"] == ""


async def test_api_key_handlers_never_expose_or_log_the_key(isolated: Path, tmp_path: Path) -> None:
    app = _app(tmp_path)
    handlers = make_settings_handlers(app)
    assert await handlers["llm.key_status"]({}) == {"configured": False}

    result = await handlers["llm.set_api_key"]({"api_key": KEY})
    assert result == {"configured": True}
    assert await handlers["llm.key_status"]({}) == {"configured": True}
    events = await app.audit.read_all()
    assert events[-1].payload == {"action": "llm.set_api_key"}
    assert KEY not in (tmp_path / "audit.jsonl").read_text(encoding="utf-8")

    with pytest.raises(ValueError, match="api_key must"):
        await handlers["llm.set_api_key"]({"api_key": "nope"})


def test_verbose_log_redacts_the_key() -> None:
    assert _summarize_params("llm.set_api_key", {"api_key": KEY}) == "api_key=<redacted>"
