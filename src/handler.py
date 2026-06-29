"""Core logic / handler for the Qt Script Runner.

This module is intentionally decoupled from Qt widgets. It:

* Scans the `scripts/` folder for `.py` files (excluding dunder files).
* Executes a selected script as a subprocess via ``QProcess``.
* Streams stdout/stderr from the subprocess back to the UI via a callback.

Using ``QProcess`` keeps the UI responsive (the script runs in a separate
process) and avoids manual threading / stdout redirection.
"""

from __future__ import annotations

import shlex
import sys
from pathlib import Path
from typing import Callable

from PySide6.QtCore import QProcess, QObject


# --------------------------------------------------------------------------- #
#  Script discovery                                                           #
# --------------------------------------------------------------------------- #
def discover_scripts(scripts_dir: str | Path) -> list[str]:
    """Return a sorted list of script names (without extension) in `scripts_dir`.

    Files starting with ``_`` are skipped so dunder / private helpers are not
    shown in the dropdown.
    """
    scripts_dir = Path(scripts_dir)
    if not scripts_dir.is_dir():
        return []

    names: list[str] = []
    for path in sorted(scripts_dir.glob("*.py")):
        if path.name.startswith("_"):
            continue
        names.append(path.stem)
    return names


# --------------------------------------------------------------------------- #
#  Handler class                                                              #
# --------------------------------------------------------------------------- #
class ScriptHandler(QObject):
    """Coordinates script discovery and execution via ``QProcess``.

    Parameters
    ----------
    scripts_dir
        Absolute path to the folder containing user scripts.
    output_callback
        Called with each line of script output (for the UI console).
    state_callback
        Optional callback invoked with ``True`` when a script starts and
        ``False`` when it finishes (to toggle UI state).
    """

    def __init__(
        self,
        scripts_dir: str | Path,
        output_callback: Callable[[str], None],
        state_callback: Callable[[bool], None] | None = None,
        parent: QObject | None = None,
    ) -> None:
        super().__init__(parent)
        self.scripts_dir = Path(scripts_dir)
        self._output = output_callback
        self._set_state = state_callback or (lambda _: None)
        self._process: QProcess | None = None

    # -- discovery -------------------------------------------------------- #
    def refresh_scripts(self) -> list[str]:
        """Re-scan the scripts folder and return the list of names."""
        names = discover_scripts(self.scripts_dir)
        if not names:
            self._output(f"[INFO] No scripts found in {self.scripts_dir}")
        return names

    # -- execution -------------------------------------------------------- #
    def run_script(self, script_name: str, args: str = "") -> None:
        """Run `script_name` as a subprocess via ``QProcess``.

        Parameters
        ----------
        script_name
            Name of the script (without extension) to run.
        args
            Raw argument string (shell-style, space-separated). Quoted
            arguments are handled by :func:`shlex.split`.

        If a script is already running, the request is ignored.
        """
        if self._process is not None and self._process.state() != QProcess.NotRunning:
            self._output("[WARN] A script is already running. Please wait.")
            return

        script_path = self.scripts_dir / f"{script_name}.py"
        if not script_path.is_file():
            self._output(f"[ERROR] Script not found: {script_path}")
            return

        # Parse the argument string the same way a shell would.
        parsed_args = shlex.split(args)

        self._output(f"[RUN] {script_name} {' '.join(parsed_args)}".rstrip())
        self._set_state(True)

        proc = QProcess(self)
        proc.setProcessChannelMode(QProcess.MergedChannels)
        proc.readyRead.connect(lambda: self._on_ready_read(proc))
        proc.finished.connect(self._on_finished)
        self._process = proc

        proc.start(sys.executable, ["-u", str(script_path), *parsed_args])

    # -- QProcess slots --------------------------------------------------- #
    def _on_ready_read(self, proc: QProcess) -> None:
        data = proc.readAll().data()
        if not data:
            return
        text = data.decode("utf-8", errors="replace")
        for line in text.splitlines():
            self._output(line)

    def _on_finished(self, exit_code: int, _exit_status) -> None:
        self._output(f"[DONE] exit code {exit_code}")
        self._set_state(False)
        # Clean up the process reference.
        if self._process is not None:
            self._process.deleteLater()
            self._process = None