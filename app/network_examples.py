"""Identify machine-specific examples for display without rewriting answers."""

from ipaddress import ip_interface
import re

# Match whole tokens so a gateway cannot match the start of another address.
TOKEN = re.compile(
    r"(?<![\w:])(?:"
    r"(?P<mac>(?:[\da-f]{2}:){5}[\da-f]{2})|"
    r"(?P<address>(?:(?:\d{1,3}\.){3}\d{1,3}|[\da-f]{0,4}:[\da-f:]{0,37}:[\da-f]{0,4})"
    r"(?:/\d{1,3})?)|"
    r"(?P<interface>(?:eth|wlan|ens|eno|enp|wlp|wls|br|tun|tap)\d[\w.-]*"
    r"|enx[\da-f]{12})|"
    r"(?P<profile>Samba)|(?P<domain>ubuntu\.com)|"
    r"(?P<port>\d{1,5})"
    r")(?!\w)",
    re.IGNORECASE,
)
PORT_CONTEXT = re.compile(r"\b(?:port|ufw\s+allow)\s+[`*]*$", re.IGNORECASE)


def example_values(text):
    """Recognize common Linux output and port arguments, excluding fixed values."""
    values = {}
    for match in TOKEN.finditer(text):
        value = match.group()
        if match.lastgroup == "address":
            try:
                address = ip_interface(value).ip
            except ValueError:
                continue
            if not (address.is_loopback or address.is_unspecified):
                values[value] = "IP address"
        elif match.lastgroup == "mac":
            if value.lower() not in {"00:00:00:00:00:00", "ff:ff:ff:ff:ff:ff"}:
                values[value] = "MAC address"
        elif match.lastgroup == "interface":
            values[value.rstrip(".")] = "Network interface"
        elif match.lastgroup == "profile":
            values[value] = "UFW profile"
        elif match.lastgroup == "domain":
            values[value] = "DNS lookup name"
        elif PORT_CONTEXT.search(text, 0, match.start()) and 0 < int(value) <= 65535:
            values[value] = "Port"
    return values


def example_parts(text, values):
    """Keep the original characters in order for Jinja to escape, including code."""
    start = 0
    for match in TOKEN.finditer(text):
        token = match.group().rstrip(".")
        # Inline code can isolate the port from its label. In longer text,
        # a matching rule number or route metric is not a port.
        if (
            match.lastgroup == "port"
            and text != token
            and not PORT_CONTEXT.search(text, 0, match.start())
        ):
            continue
        if token in values:
            yield text[start : match.start()], None
            yield token, values[token]
            start = match.start() + len(token)
    yield text[start:], None
