"""Qt UI definition for the script runner tool.

The widget tree is defined in ``ui.ui`` (Qt Designer XML) and loaded at
runtime via :func:`PySide6.QtUiTools.QUiLoader`. This module keeps only
the thin wrapper class that exposes a public API for the handler.

The UI itself knows nothing about script execution logic — ``main.py``
creates the UI and the handler and wires them together.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QFile
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import (
    QComboBox,
    QLineEdit,
    QMainWindow,
    QPlainTextEdit,
    QPushButton,
)


_UI_PATH = Path(__file__).resolve().parent / "ui.ui"


class ScriptRunnerUI(QMainWindow):
    """The main application window.

    Widgets are loaded from ``ui.ui`` and exposed as attributes:
    ``script_dropdown``, ``run_button``, ``refresh_button``,
    ``args_input``, ``console``.
    """

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Qt Script Runner")
        self.resize(720, 520)

        # Load the widget tree from the .ui file (a plain QWidget).
        loader = QUiLoader()
        file = QFile(str(_UI_PATH))
        if not file.open(QFile.ReadOnly):
            raise RuntimeError(f"Cannot open {_UI_PATH}: {file.errorString()}")
        try:
            central = loader.load(file, self)
        finally:
            file.close()

        self.setCentralWidget(central)

        # Promote loaded child widgets to attributes for easy access.
        self.script_dropdown = central.findChild(QComboBox, "script_dropdown")
        self.run_button = central.findChild(QPushButton, "run_button")
        self.refresh_button = central.findChild(QPushButton, "refresh_button")
        self.args_input = central.findChild(QLineEdit, "args_input")
        self.console = central.findChild(QPlainTextEdit, "console")

        # Ensure a monospace feel for the console.
        font = self.console.font()
        font.setStyleHint(font.StyleHint.Monospace)
        self.console.setFont(font)

    # ------------------------------------------------------------------ #
    # Public API used by the handler to interact with the UI             #
    # ------------------------------------------------------------------ #
    def set_scripts(self, script_names: list[str]) -> None:
        """Replace the dropdown contents with `script_names`."""
        self.script_dropdown.clear()
        self.script_dropdown.addItems(script_names)

    def get_selected_script(self) -> str:
        """Return the currently selected script name (or empty string)."""
        return self.script_dropdown.currentText()

    def get_arguments(self) -> str:
        """Return the raw arguments string from the input field."""
        return self.args_input.text().strip()

    def append_output(self, text: str) -> None:
        """Append `text` to the console."""
        self.console.appendPlainText(text)

    def clear_console(self) -> None:
        self.console.clear()

    def set_running(self, running: bool) -> None:
        """Toggle the enabled state of the run button."""
        self.run_button.setEnabled(not running)