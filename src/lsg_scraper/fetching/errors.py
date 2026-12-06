"""Errors raised while downloading pages."""


class FetchError(Exception):
    """A page could not be downloaded, even after the allowed retries."""


class RobotsDisallowedError(FetchError):
    """robots.txt does not allow this tool to download the URL."""
