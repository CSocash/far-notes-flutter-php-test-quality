"""Sends a path exactly as written. Playwright's request contexts, like browsers, resolve ".." before sending."""

import http.client
from urllib.parse import urlparse


def raw_get(base_url, path, cookie=None):
    """Returns the response (status and headers) and its body as bytes."""
    url = urlparse(base_url)
    connection = http.client.HTTPConnection(url.hostname, url.port, timeout=10)
    try:
        connection.request("GET", path, headers={"Cookie": cookie} if cookie else {})
        res = connection.getresponse()
        return res, res.read()
    finally:
        connection.close()
