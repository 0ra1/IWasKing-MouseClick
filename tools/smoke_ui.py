from __future__ import annotations

import tempfile
from pathlib import Path

from iwasking_mouseclick.ui import MainApp


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="iwasking-smoke-") as temporary:
        app = MainApp(base_dir=Path(temporary), enable_hooks=False)
        app.update_idletasks()
        assert app.title().startswith("IWasKing MouseClick")
        assert app.winfo_width() >= 940
        assert len(app.store.shortcuts) == 5
        app.destroy()
    print("UI smoke test passed")


if __name__ == "__main__":
    main()
