"""AWS_DEFAULT_REGION sets the default `region` of regional tools."""

import importlib
import inspect

import pytest

from aws_readonly_mcp import server


@pytest.mark.parametrize(
    "env,expected",
    [(None, "us-east-1"), ("", "us-east-1"), ("ap-southeast-2", "ap-southeast-2")],
)
def test_default_region_from_env(monkeypatch, env, expected):
    if env is None:
        monkeypatch.delenv("AWS_DEFAULT_REGION", raising=False)
    else:
        monkeypatch.setenv("AWS_DEFAULT_REGION", env)
    try:
        reloaded = importlib.reload(server)
        assert reloaded.DEFAULT_REGION == expected
        defaults = {
            name: inspect.signature(fn).parameters["region"].default
            for name, fn in vars(reloaded).items()
            if inspect.isfunction(fn)
            and "region" in inspect.signature(fn).parameters
            and not name.startswith("_")
        }
        assert defaults and set(defaults.values()) == {expected}
    finally:
        monkeypatch.undo()
        importlib.reload(server)
