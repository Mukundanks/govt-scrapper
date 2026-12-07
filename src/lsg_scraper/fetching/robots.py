"""Read robots.txt and decide whether a URL may be downloaded."""

import urllib.parse
import urllib.robotparser

# Only web URLs have a robots.txt.
_WEB_SCHEMES = ("http", "https")


def robots_url_for(url: str) -> str:
    """Return the robots.txt URL for the site that hosts ``url``.

    Example: ``https://example.org/a/b?x=1`` gives ``https://example.org/robots.txt``.

    Args:
        url: Any absolute URL on the site.

    Returns:
        The absolute URL of the site's robots.txt.

    Raises:
        ValueError: If ``url`` is not an absolute ``http`` or ``https`` URL.
    """
    parts = urllib.parse.urlsplit(url)
    if parts.scheme not in _WEB_SCHEMES or not parts.netloc:
        raise ValueError(f"Expected an absolute http or https URL, got {url!r}.")
    # netloc keeps the port (for example "example.org:8080"); the path, query
    # and fragment of the page are dropped.
    return urllib.parse.urlunsplit((parts.scheme, parts.netloc, "/robots.txt", "", ""))


class RobotsPolicy:
    """The rules of one robots.txt file, for one User-Agent.

    Uses Python's built-in ``urllib.robotparser`` to read the rules.
    """

    def __init__(self, robots_txt: str, user_agent: str) -> None:
        """Parse the robots.txt text.

        The text is given by the caller, so this class never downloads
        anything: ``read()`` and ``set_url()`` of the parser are never called.

        Args:
            robots_txt: The full text of the robots.txt file.
            user_agent: The User-Agent this tool sends.
        """
        self._parser = urllib.robotparser.RobotFileParser()
        self._parser.parse(robots_txt.splitlines())
        self._user_agent = user_agent

    def is_allowed(self, url: str) -> bool:
        """Return True if robots.txt allows this User-Agent to download ``url``.

        An empty robots.txt allows everything, which is the standard meaning.

        Args:
            url: The absolute URL to check.

        Returns:
            True if allowed, False if disallowed.
        """
        return self._parser.can_fetch(self._user_agent, url)
