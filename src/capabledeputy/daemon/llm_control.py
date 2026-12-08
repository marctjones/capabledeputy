"""Operator control over the planner model and its API key.

Two operations back the GUI/daemon settings surface:

* ``swap_planner`` rebuilds the planner client for a new ``llm_model`` and
  installs it on the running ``App`` so the next turn uses it; no restart.
* ``save_api_key`` writes the Anthropic key to the user-global key file
  (mode 0600) that ``capabledeputy.secrets`` already reads on launch, and
  updates the live process so the change applies immediately.

The key is never returned, logged, or written to the audit log.
"""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

from capabledeputy.app import App
from capabledeputy.llm.client import LLMClient
from capabledeputy.llm.factory import default_llm_model_spec, make_client_for_model
from capabledeputy.secrets import ENV_VAR, USER_CONFIG_KEY_PATH, load_anthropic_api_key

_KEY_PREFIX = "sk-ant-"


def build_planner(model: str) -> LLMClient:
    """Construct the client for ``model`` ('' means the platform default)."""
    spec = model or default_llm_model_spec()
    if not spec.startswith("mlx/"):
        # The key file is otherwise read only at daemon start, and only when the
        # startup model was already a Claude one.
        load_anthropic_api_key([USER_CONFIG_KEY_PATH])
    return make_client_for_model(spec)


def swap_planner(app: App, client: LLMClient) -> None:
    """Install ``client`` as the planner (and the extractor if it shared one)."""
    previous = app.llm_client
    app.llm_client = client
    if app.quarantined_llm is None or app.quarantined_llm is previous:
        app.quarantined_llm = client
    # The role-routing pool would otherwise keep serving the old local models.
    app.model_pool = None


def normalize_api_key(raw: object) -> str:
    key = raw.strip() if isinstance(raw, str) else ""
    if not key or any(ch.isspace() for ch in key):
        raise ValueError("api_key must be a single non-empty token")
    if not key.startswith(_KEY_PREFIX):
        raise ValueError(f"api_key must start with {_KEY_PREFIX!r}")
    return key


def key_is_configured(path: Path | None = None) -> bool:
    target = path or USER_CONFIG_KEY_PATH
    if os.environ.get(ENV_VAR):
        return True
    return target.is_file() and bool(target.read_text(encoding="utf-8").strip())


def save_api_key(raw: object, path: Path | None = None) -> None:
    key = normalize_api_key(raw)
    target = path or USER_CONFIG_KEY_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    target.parent.chmod(0o700)
    fd, tmp_name = tempfile.mkstemp(dir=target.parent, prefix=".api.key.")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(key + "\n")
        os.chmod(tmp_name, 0o600)
        os.replace(tmp_name, target)
    except BaseException:
        Path(tmp_name).unlink(missing_ok=True)
        raise
    os.environ[ENV_VAR] = key
