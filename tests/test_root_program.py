"""The root program ``latex-toolkit`` of the checkout: help, the machine install (link, shims, environment), pass-through.

The program runs in a child process with a home, data folder and PATH of its own. The environment that ``install``
makes is prepared by hand (a folder with the record that ``install`` writes, and a ``python`` that runs the Python of
these tests), so no test needs the network or builds a virtual environment; the fallback to older Pythons is tested
with the build replaced. A real install is out of scope here.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path
from types import ModuleType, SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "latex-toolkit"
links = pytest.mark.skipif(os.name == "nt", reason="Windows gets shims")


@dataclass(frozen=True)
class Result:
    code: int
    out: str
    err: str


Run = Callable[..., Result]


def load_script() -> ModuleType:
    """Load the root program as a module, to call its functions."""
    loader = SourceFileLoader("latex_toolkit_root_program", str(SCRIPT))
    spec = spec_from_loader(loader.name, loader)
    assert spec is not None
    module = module_from_spec(spec)
    loader.exec_module(module)
    return module


@pytest.fixture
def folder(tmp_path: Path) -> Path:
    """The --bin folder of the tests (with a space in its name)."""
    return tmp_path / "my bin"


@pytest.fixture
def env(tmp_path: Path) -> Path:
    """Where ``install`` makes the environment, given the variables that ``run`` sets."""
    base = tmp_path / ("localappdata" if os.name == "nt" else "data")
    return base / "latex-toolkit" / "venv"


@pytest.fixture
def run(tmp_path: Path, folder: Path) -> Run:
    """Run the script in ``tmp_path`` with a home of its own and ``folder`` first on PATH."""
    work = tmp_path / "work"
    work.mkdir()
    path = [entry for entry in os.environ["PATH"].split(os.pathsep) if entry]

    def call(*args: str, stdin: str | None = None) -> Result:
        environment = {key: value for key, value in os.environ.items() if key not in ("VIRTUAL_ENV", "PYTHONPATH")}
        environment.update(
            HOME=str(tmp_path),
            USERPROFILE=str(tmp_path),
            XDG_DATA_HOME=str(tmp_path / "data"),
            LOCALAPPDATA=str(tmp_path / "localappdata"),
            PATH=os.pathsep.join([str(folder), *path]),
        )
        done = subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            cwd=work,
            env=environment,
            input=stdin,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        return Result(done.returncode, done.stdout, done.stderr)

    return call


def prepare(env: Path, checkout: Path = ROOT, digest: str | None = None) -> None:
    """Make the folder of an environment as ``install`` leaves it, whose ``python`` runs the Python of these tests."""
    bin_dir = env / ("Scripts" if os.name == "nt" else "bin")
    bin_dir.mkdir(parents=True)
    (env / "pyvenv.cfg").write_text("home = /usr/bin\n", encoding="utf-8")
    python = bin_dir / ("python.exe" if os.name == "nt" else "python")
    python.write_text(f'#!/bin/sh\nexec "{sys.executable}" "$@"\n', encoding="utf-8")
    python.chmod(python.stat().st_mode | stat.S_IEXEC)
    digest = digest or hashlib.sha256((ROOT / "pyproject.toml").read_bytes()).hexdigest()
    record = {"checkout": str(checkout), "pyproject": digest, "version": "0.2.0"}
    (env / "latex-toolkit-install.json").write_text(json.dumps(record), encoding="utf-8")


# ---------------------------------------------------------------------------------------------------------------------
# Help and the command line


@pytest.mark.parametrize("args", [(), ("help",), ("--help",), ("-h",)], ids=["none", "help", "--help", "-h"])
def test_the_general_help_lists_every_command_with_examples(run: Run, args: tuple[str, ...]) -> None:
    """The help names the machine commands and every command for text, with one line each, and examples."""
    result = run(*args)

    assert result.code == 0
    for name in ("install", "uninstall", "status", "help"):
        assert f"\n  {name} " in result.out
    for name in ("sentence-per-line", "full-normalize", "math-dollar2latex", "mdt-sentence-per-line", "template"):
        assert f"\n  {name} " in result.out
    assert "examples:\n  ./latex-toolkit install" in result.out and "docs/README.md" in result.out


@pytest.mark.parametrize("command", ["install", "uninstall", "status"])
def test_the_help_of_a_machine_command(run: Run, command: str) -> None:
    """``help COMMAND`` is ``COMMAND --help``, with its options and examples."""
    text = run("help", command).out

    assert text == run(command, "--help").out == run(command, "-h").out
    assert f"usage: latex-toolkit {command} [options]" in text and "--bin DIR" in text
    assert "examples:\n  " in text and f"latex-toolkit {command}" in text.split("examples:")[1]


def test_wrong_command_lines_exit_2(run: Run) -> None:
    """An unknown command, an unknown help topic and an unknown option exit with status 2."""
    unknown = run("frobnicate")

    assert unknown.code == 2
    assert "latex-toolkit: unknown command 'frobnicate' (known: install, uninstall, status, help, " in unknown.err
    assert run("help", "frobnicate").code == 2
    assert run("install", "--nonsense").code == 2


def test_the_version(run: Run) -> None:
    """``--version`` prints the program name and the version of pyproject.toml."""
    assert run("--version").out == "latex-toolkit 0.2.0\n"


def test_the_windows_shim_runs_this_script() -> None:
    """``latex-toolkit.cmd`` runs the root program with the Python on PATH, in CRLF lines."""
    shim = b'@echo off\r\npython "%~dp0latex-toolkit" %*\r\nexit /b %ERRORLEVEL%\r\n'

    assert (ROOT / "latex-toolkit.cmd").read_bytes() == shim


def test_the_root_has_only_this_program() -> None:
    """The top of the checkout holds one program, ``latex-toolkit``, and its Windows shim."""
    programs = [path.name for path in ROOT.iterdir() if path.is_file() and path.suffix in ("", ".py", ".cmd", ".sh")]

    assert sorted(name for name in programs if not name.startswith(".")) == ["latex-toolkit", "latex-toolkit.cmd"]


# ---------------------------------------------------------------------------------------------------------------------
# Commands for text


def test_without_an_environment_a_command_says_to_install(run: Run) -> None:
    """A command for text before ``install`` exits with status 1 and names ``latex-toolkit install``."""
    result = run("sentence-per-line", "--stdin", stdin="One. Two.")

    assert result.code == 1 and result.out == ""
    assert "run: latex-toolkit install" in result.err


@pytest.mark.skipif(os.name == "nt", reason="the prepared environment's python is a sh script")
def test_stdin_passes_through_the_environment_unchanged(run: Run, env: Path) -> None:
    """``latex-toolkit sentence-per-line --stdin`` writes exactly the formatted text, as Emacs filters expect."""
    prepare(env)

    result = run("sentence-per-line", "--stdin", stdin="First sentence. Second sentence.\n")

    assert result.code == 0, result.err
    assert result.out == "First sentence.\nSecond sentence.\n"
    assert result.err == ""


@pytest.mark.skipif(os.name == "nt", reason="the prepared environment's python is a sh script")
def test_the_help_of_a_command_for_text_comes_from_the_command(run: Run, env: Path) -> None:
    """``help sentence-per-line`` is ``sentence-per-line --help``, with the shared options."""
    prepare(env)

    text = run("help", "sentence-per-line").out

    assert text == run("sentence-per-line", "--help").out
    assert text.startswith("usage: latex-toolkit sentence-per-line")
    for option in ("--stdin", "--clipboard", "--output", "--no-backup"):
        assert option in text


# ---------------------------------------------------------------------------------------------------------------------
# install, status, uninstall


@links
def test_install_links_the_program_and_repeating_it_changes_nothing(run: Run, folder: Path, env: Path) -> None:
    """``install`` links latex-toolkit to this file; again, everything is ``ok``; ``status`` agrees."""
    prepare(env)

    first = run("install", "--bin", str(folder))

    assert first.code == 0, first.err
    assert "ok       environment" in first.out and "(unchanged)" in first.out
    assert sorted(path.name for path in folder.iterdir()) == ["latex-toolkit"]
    assert os.readlink(folder / "latex-toolkit") == str(SCRIPT)
    again = run("install", "--bin", str(folder))
    assert again.code == 0
    assert [line.split()[0] for line in again.out.splitlines()][:2] == ["ok", "ok"]
    status = run("status", "--bin", str(folder))
    assert status.code == 0, status.out
    assert f"ok       latex-toolkit: {folder / 'latex-toolkit'}" in status.out


def test_a_dry_run_without_an_environment_changes_nothing(run: Run, folder: Path, env: Path) -> None:
    """``install --dry-run`` says what it would make and makes nothing."""
    result = run("install", "--bin", str(folder), "--dry-run")

    assert result.code == 0, result.err
    assert result.out.startswith("would    make environment ")
    assert f"would    link {folder / 'latex-toolkit'} -> {SCRIPT}" in result.out or os.name == "nt"
    assert not env.exists() and not folder.exists()


@links
def test_uninstall_removes_the_link_and_the_environment_and_keeps_other_files(
    run: Run, folder: Path, env: Path
) -> None:
    """``uninstall -n`` changes nothing; ``uninstall`` removes only its link and the environment."""
    prepare(env)
    run("install", "--bin", str(folder))
    (folder / "other").write_text("x", encoding="utf-8")

    dry = run("uninstall", "--bin", str(folder), "-n")
    assert dry.code == 0 and "would" in dry.out and (folder / "latex-toolkit").is_symlink() and env.is_dir()
    done = run("uninstall", "--bin", str(folder))

    assert done.code == 0
    assert sorted(path.name for path in folder.iterdir()) == ["other"]
    assert not env.exists()
    assert run("status", "--bin", str(folder)).out.startswith("-        environment")


@links
def test_a_file_of_another_program_is_kept_unless_forced(run: Run, folder: Path, env: Path) -> None:
    """A latex-toolkit that install did not write is kept (exit 1, status a problem) unless --force."""
    prepare(env)
    folder.mkdir()
    other = folder / "latex-toolkit"
    other.write_text("#!/bin/sh\necho mine\n", encoding="utf-8")

    kept = run("install", "--bin", str(folder))

    assert kept.code == 1 and "kept     " in kept.out
    assert not other.is_symlink()
    assert run("status", "--bin", str(folder)).code == 1
    forced = run("install", "--bin", str(folder), "--force")
    assert forced.code == 0 and other.is_symlink()


def test_a_folder_in_place_of_the_environment_is_never_replaced(run: Run, folder: Path, env: Path) -> None:
    """A folder at the environment's place that install did not make is kept, and install fails."""
    env.mkdir(parents=True)
    (env / "mine.txt").write_text("x", encoding="utf-8")

    result = run("install", "--bin", str(folder))

    assert result.code == 1 and "is not an environment of latex-toolkit install" in result.out
    assert (env / "mine.txt").is_file()


def test_shims_run_this_file_and_switching_back_to_links_removes_them(run: Run, folder: Path, env: Path) -> None:
    """``--shim`` writes a sh and a .cmd shim with a marker line; a link install afterwards removes them."""
    prepare(env)

    result = run("install", "--bin", str(folder), "--shim")

    assert result.code == 0, result.out
    sh = (folder / "latex-toolkit").read_text(encoding="utf-8")
    cmd = (folder / "latex-toolkit.cmd").read_bytes().decode("utf-8")
    assert sh.startswith("#!/bin/sh\n# latex-toolkit shim: written by latex-toolkit install\nexec ")
    assert cmd.startswith("@echo off\r\nrem latex-toolkit shim: written by latex-toolkit install\r\n")
    assert SCRIPT.as_posix() in sh
    assert run("install", "--bin", str(folder), "--shim").out.count("(unchanged)") == 3
    if os.name != "nt":
        back = run("install", "--bin", str(folder))
        assert back.code == 0 and (folder / "latex-toolkit").is_symlink() and not (folder / "latex-toolkit.cmd").exists()


@pytest.mark.parametrize(
    ("checkout", "digest", "said"),
    [
        pytest.param("elsewhere", None, "runs another checkout", id="other-checkout"),
        pytest.param(None, "0" * 64, "is out of date: pyproject.toml changed", id="stale"),
    ],
)
def test_status_finds_an_environment_of_another_checkout_or_an_old_one(
    run: Run, folder: Path, env: Path, tmp_path: Path, checkout: str | None, digest: str | None, said: str
) -> None:
    """``status`` reports an environment of another checkout or an old pyproject.toml; install would update it."""
    prepare(env, tmp_path / checkout if checkout else ROOT, digest)

    result = run("status", "--bin", str(folder))

    assert result.code == 1
    assert result.out.startswith(f"problem  environment {env} {said}")
    assert "would    update environment" in run("install", "--bin", str(folder), "-n").out


@links
def test_a_link_of_a_moved_checkout_is_ours_and_replaced(run: Run, folder: Path, env: Path, tmp_path: Path) -> None:
    """A link to a latex-toolkit that is gone counts as ours: status reports it, install replaces it."""
    prepare(env)
    folder.mkdir()
    (folder / "latex-toolkit").symlink_to(tmp_path / "gone" / "latex-toolkit")

    assert run("status", "--bin", str(folder)).code == 1
    result = run("install", "--bin", str(folder))

    assert result.code == 0 and f"updated  link {folder / 'latex-toolkit'} -> {SCRIPT}" in result.out


# ---------------------------------------------------------------------------------------------------------------------
# The Python of the environment: falling back when a dependency has no build

UV_UNSOLVABLE = "error: No solution found when resolving dependencies\n  cause: a dependency has no wheels for cp315"


def fake_machine(monkeypatch: pytest.MonkeyPatch, script: ModuleType, installed: set[int]) -> list[str | None]:
    """Pretend that the Pythons 3.``installed`` are here and that only 3.14 or older can be built; return the tries."""
    tried: list[str | None] = []
    monkeypatch.setattr(script, "has_python", lambda minor: minor in installed)
    which = lambda name: "/usr/bin/uv" if name == "uv" else None  # noqa: E731
    monkeypatch.setattr(script, "shutil", SimpleNamespace(which=which, rmtree=shutil.rmtree))
    running = SimpleNamespace(major=3, minor=15)
    monkeypatch.setattr(script, "sys", SimpleNamespace(version_info=running, stderr=sys.stderr, executable=sys.executable))

    def build(env: Path, python: str | None, fresh: bool) -> str | None:
        tried.append(python)
        minor = script.minor_of(python)
        return None if minor is not None and minor <= 14 else f"uv pip install failed:\n{UV_UNSOLVABLE}"

    monkeypatch.setattr(script, "build_env", build)
    return tried


def test_without_python_install_falls_back_to_the_newest_older_installed_python(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """When a dependency has no build for the running Python, install tries the newest older one."""
    script = load_script()
    tried = fake_machine(monkeypatch, script, installed={12, 14})

    assert script.install_env(tmp_path / "venv", argparse.Namespace(python=None, reinstall=False, dry_run=False))

    assert tried == [None, "3.14"]
    assert "no build for Python 3.15; trying 3.14" in capsys.readouterr().out
