"""Entry point for the Qt Script Runner tool.

Run with:  python main.py

This is the single place where the UI and the logic handler are
instantiated and wired together. Neither layer knows about the other —
they communicate purely through a callback passed here.
"""

from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication

from src.handler import ScriptHandler
from ui.ui import ScriptRunnerUI


def main() -> int:
    app = QApplication(sys.argv)

    # 1. Create the UI (pure widgets, no logic).
    ui = ScriptRunnerUI()

    # 2. Create the logic handler, passing the UI's methods as callbacks.
    #    This is the only coupling point.
    scripts_dir = Path(__file__).resolve().parent / "scripts"
    handler = ScriptHandler(
        scripts_dir=scripts_dir,
        output_callback=ui.append_output,
        state_callback=ui.set_running,
    )

    # 3. Wire UI button signals to handler methods.
    def on_run() -> None:
        name = ui.get_selected_script()
        if not name:
            ui.append_output("[WARN] No script selected.")
            return
        handler.run_script(name, ui.get_arguments())

    def on_refresh() -> None:
        ui.set_scripts(handler.refresh_scripts())

    ui.run_button.clicked.connect(on_run)
    ui.refresh_button.clicked.connect(on_refresh)

    # 4. Initial population.
    on_refresh()

    ui.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())