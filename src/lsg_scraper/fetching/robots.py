"""Read robots.txt and decide whether a URL may be downloaded."""


def robots_url_for(url: str) -> str:
    """Return the robots.txt URL for the site that hosts ``url``.

    Example: ``https://example.org/a/b?x=1`` gives ``https://example.org/robots.txt``.

    Args:
        url: Any absolute URL on the site.

    Returns:
        The absolute URL of the site's robots.txt.

    Raises:
        NotImplementedError: Until Sprint 1.
    """
    raise NotImplementedError("Sprint 1: Engineer A")


class RobotsPolicy:
    """The rules of one robots.txt file, for one User-Agent.

    Uses Python's built-in ``urllib.robotparser`` to read the rules.
    """

    def __init__(self, robots_txt: str, user_agent: str) -> None:
        """Parse the robots.txt text.

        Args:
            robots_txt: The full text of the robots.txt file.
            user_agent: The User-Agent this tool sends.

        Raises:
            NotImplementedError: Until Sprint 1.
        """
        raise NotImplementedError("Sprint 1: Engineer A")

    def is_allowed(self, url: str) -> bool:
        """Return True if robots.txt allows this User-Agent to download ``url``.

        Args:
            url: The absolute URL to check.

        Returns:
            True if allowed, False if disallowed.

        Raises:
            NotImplementedError: Until Sprint 1.
        """
        raise NotImplementedError("Sprint 1: Engineer A")
