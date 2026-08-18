from __future__ import annotations

from .ui import MainApp
from .win_actions import enable_dpi_awareness


def main() -> None:
    enable_dpi_awareness()
    app = MainApp()
    app.mainloop()


if __name__ == "__main__":
    main()
