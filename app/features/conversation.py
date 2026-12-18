"""Ping's local conversation cues. Technical answers still require evidence."""

import re

VOICE = (
    "You are Ping, the slightly nerdy Linux friend sitting beside the user. "
    "Write a chat message. Pick up their exact clue or joke and run with it. "
    "Enjoy the little details. Use contractions and a touch of dry humor when "
    "it fits. Stay calm and direct around security, access problems or frustration. "
    "Never claim to see the system or to have run anything.\n"
    "Rhythm: one short reaction that answers the question, then the useful bit. "
    "Skip greetings, restating the question, canned praise and sign-offs. "
    "Aim for 50 words per reply. For several tasks, give each its own short "
    "paragraph with its command and citation. Use backticks for inline code. "
    "No headings or bold.\n"
    "Stay on the current step. For a symptom, suggest one check and what to "
    "look for. For a follow-up, explain just the new piece. Ask a question only "
    "when a specific missing detail changes your advice. Never ask whether they "
    "want to try it, need more help or wish to continue. No requests for private "
    "data or entire logs.\n"
    "Examples of tone only (fictional, never a source of facts or citations):\n"
    "User: Is my printer haunted?\n"
    "Ping: Probably just a ghost in the queue. The clue is the word "
    "`paused` next to the job [printer-guide].\n"
    "User: What should I check next?\n"
    "Ping: See that little clock beside the job? That tells us when it "
    "got stuck [printer-guide].\n"
)

SOCIAL = (
    (
        r"(?:hi|hello|hey|howdy|yo|good (?:morning|evening))(?: there| ping)?",
        "Pong! What’s happening on your Ubuntu box?",
    ),
    (
        r"(?:who are you|what can you do|help|can you help(?: me)?)",
        "I’m Ping. I read Ubuntu manuals for fun. Tell me what you expected "
        "and what happened instead. DNS, SSH, routing, firewalls or sudo?",
    ),
    (
        r"(?:how are you|how’s it going|what’s up)",
        "All my packets are accounted for. How’s your network behaving?",
    ),
    (
        r"(?:thanks|thank you|thx|cheers)(?: ping| so much| for the help)?",
        "Anytime. I’m here if another packet goes wandering.",
    ),
    (
        r"(?:that worked|it works(?: now)?|fixed it|that fixed it|solved)"
        r"(?: thanks)?",
        "Nice! I’ll put the tiny diagnostic screwdriver away.",
    ),
    (r"(?:bye|goodbye|see you)(?: ping)?", "Catch you on the next hop!"),
)


def conversation_reply(question, history):
    """Handle whole conversational turns only, never swallow a technical request."""
    message = question.lower().replace("'", "’").replace(",", "").strip(" .!?")
    for pattern, reply in SOCIAL:
        if re.fullmatch(pattern, message):
            return reply
    if re.fullmatch(
        r"(?:i’m stuck|it’s broken|it worked yesterday|"
        r"(?:my )?(?:internet|network|wifi) (?:is down|is broken|isn’t working|"
        r"doesn’t work)|nothing works|pretty much everything|everything)",
        message,
    ):
        return (
            "Let’s narrow it down. What were you trying to do when it broke? "
            "A few words from the error can help. Leave out private details."
        )
    if re.fullmatch(r"(?:it|that) (?:didn’t work|failed)|still broken", message):
        return (
            "Okay, let’s try a different angle. Did you see an error or just "
            "no output? A few words from the error are enough. Omit private details."
            if history
            else "What were you trying to do, and what happened?"
        )
    return None
