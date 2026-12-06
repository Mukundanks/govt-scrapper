"""The Flask app behind the local web UI."""

from pathlib import Path

from flask import Flask


def create_app(sites_dir: Path, project_root: Path) -> Flask:
    """Build the Flask app.

    Routes:

    - ``GET /``: the one HTML page (``templates/index.html``).
    - ``POST /start``: start a run in the background. Refused while a run is going.
    - ``GET /status``: the current ``ProgressSnapshot`` as JSON. The page asks
      for it every second with plain JavaScript.

    The page shows what spec section 7 lists: status, progress, current URL,
    count check (green or red), the data table and the result. No frontend
    framework and no external CDN files.

    Args:
        sites_dir: The folder holding the site settings files.
        project_root: The project folder.

    Returns:
        The configured Flask app.

    Raises:
        NotImplementedError: Until Sprint 2.
    """
    raise NotImplementedError("Sprint 2: Engineer A")


def serve(sites_dir: Path, project_root: Path, port: int = 5000) -> None:
    """Start the web UI and serve it until stopped.

    Binds to ``127.0.0.1`` only, so other computers cannot reach it, and
    keeps Flask debug mode off.

    Args:
        sites_dir: The folder holding the site settings files.
        project_root: The project folder.
        port: The local port to listen on.

    Raises:
        NotImplementedError: Until Sprint 2.
    """
    raise NotImplementedError("Sprint 2: Engineer A")
