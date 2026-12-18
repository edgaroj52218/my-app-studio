"""Narrow checks for commands and machine-specific claims in Ping replies."""

import re

from app import network_examples

_LABEL = re.compile(
    r"(?:field|section|line|label)\s+(?:(?:called|named|labeled)\s+)?"
    r"[`“\"]([^`”\"\n]+)[`”\"]",
    re.I,
)
_COMMAND = (
    r"(?:sudo|ufw|resolvectl|dig|journalctl|netplan|ethtool|sshd|"
    r"ip(?=\s+(?:addr(?:ess)?|link|route|neigh|rule|-[46])\b))"
)
_PLAIN = re.compile(
    rf"(?<![\w/]){_COMMAND}\s+(?!(?:shell|policy|commands?|permissions?|"
    r"privileges?|access|authorization|rules?|firewall|profiles?)\b)"
    r"[^\n`,!?\[\]]+?(?=[.,!?]?(?:$|\n|\s*\[)|[,.!?](?:\s|$)|"
    r"\s+(?:to|for|if|and|on|with|before|then|which|from|in|as|or)\s)"
)


def _quoted(text, evidence):
    """Match literal snippets on token boundaries, including command arguments."""
    return bool(re.search(r"(?<![\w-])" + re.escape(text) + r"(?![\w-])", evidence))


def supported_literals(text, evidence):
    """Check terminal lines, inline commands, common prose commands and field labels."""
    snippets = _LABEL.findall(text)
    for index, section in enumerate(text.split("```")):
        if index % 2:
            lines = section.strip().splitlines()
            if lines and lines[0].lower() in {"bash", "sh", "shell", "console", "text"}:
                lines = lines[1:]
            snippets.extend(
                line.strip().removeprefix("$ ") for line in lines if line.strip()
            )
        else:
            for offset, part in enumerate(section.split("`")):
                if offset % 2:
                    if re.match(rf"(?:{_COMMAND}|ip)\s", part):
                        snippets.append(part.strip())
                else:
                    snippets.extend(_PLAIN.findall(part))
    return all(_quoted(value, evidence) for value in snippets)


def asks_about_machine(question):
    """Recognize requests for observed values, including contracted questions."""
    return bool(
        re.search(
            r"\b(right now|currently|my (?:actual|current)|"
            r"(?:what|which|tell me|show me|give me)(?:['’]s| is| are)? "
            r"(?:my|this)(?: (?:vm|machine|computer|system|server)(?:['’]s)?)? "
            r"(?:default )?(?:gateway|ip|address|dns|interface|route)|"
            r"my (?:vm|machine|computer|system|server) (?:using|use)|"
            r"(?:gateway|ip|address|dns|interface) (?:am i|is my|does my))\b",
            question,
            re.I,
        )
    )


def misleading_claim(text, question):
    """Reject an assigned sample address or an equation of gateway and destination."""
    if re.search(
        r"\b(?:gateway|next hop|`?via`?|one)(?: address)?"
        r"(?:['’]s| is| represents| means) (?:the |your )?(?:final )?destination\b",
        text,
        re.I,
    ):
        return True
    live_claim = re.search(
        r"\byour (?:vm['’]s )?(?:default )?(?:gateway|ip|address|dns server)"
        r"(?: address)? (?:is|equals|uses|points to)\b",
        text,
        re.I,
    )
    return bool(live_claim or asks_about_machine(question)) and (
        "IP address" in network_examples.example_values(text).values()
    )
