import re

# Characters Discord renders as emojis. Deliberately leaves out ™, © and ®,
# which are common in game names and are plain text to Discord.
_EMOJI = (
    "[\U0001f000-\U0001faff"
    "\u203c\u2049\u2139\u2194-\u2199\u21a9\u21aa\u231a\u231b\u2328\u23cf"
    "\u23e9-\u23f3\u23f8-\u23fa\u24c2\u25aa\u25ab\u25b6\u25c0\u25fb-\u25fe"
    "\u2600-\u2604\u260e\u2611\u2614\u2615\u2618\u261d\u2620\u2622\u2623"
    "\u2626\u262a\u262e\u262f\u2638-\u263a\u2640\u2642\u2648-\u2653\u265f"
    "\u2660\u2663\u2665\u2666\u2668\u267b\u267e\u267f\u2692-\u2697\u2699"
    "\u269b\u269c\u26a0\u26a1\u26a7\u26aa\u26ab\u26b0\u26b1\u26bd\u26be"
    "\u26c4\u26c5\u26c8\u26ce\u26cf\u26d1\u26d3\u26d4\u26e9\u26ea"
    "\u26f0-\u26f5\u26f7-\u26fa\u26fd\u2702\u2705\u2708-\u270d\u270f\u2712"
    "\u2714\u2716\u271d\u2721\u2728\u2733\u2734\u2744\u2747\u274c\u274e"
    "\u2753-\u2755\u2757\u2763\u2764\u2795-\u2797\u27a1\u27b0\u27bf"
    "\u2934\u2935\u2b05-\u2b07\u2b1b\u2b1c\u2b50\u2b55\u3030\u303d\u3297\u3299]"
)
# An emoji plus any variation selectors, joiners and tag characters after it.
_EMOJI_SEQUENCE = re.compile(f"(?:{_EMOJI}[\ufe0f\u200d\U000e0020-\U000e007f]*)+")
# What turns a plain character into an emoji (e.g. "1" into a keycap).
_EMOJI_MODIFIERS = re.compile("[\ufe0f\u20e3]")


def link_label(name: str) -> str:
    """Returns `name` made safe to use as the label of a `[label](url)` link.

    Discord shows the raw markdown instead of a link if the label contains
    an emoji, so they're removed.\n
    Example: 'Tormentor❌Punisher' --> 'Tormentor Punisher'"""
    label = _EMOJI_MODIFIERS.sub("", _EMOJI_SEQUENCE.sub(" ", name))
    if label == name:
        return name
    return " ".join(label.split()) or "View on CEDB"


def get_item_from_list(ce_id, list):
    """Return the object who's Challenge Enthusiast
    ID is provided by `ce_id`."""
    for item in list:
        if item.ce_id == ce_id:
            return item
    return None


def get_index_from_list(ce_id, list):
    """Returns the index of the object provided by `ce_id`."""
    for i in range(len(list)):
        if list[i].ce_id == ce_id:
            return i
    return -1


def replace_item_in_list(ce_id, item, list) -> list:
    """Replaces the object who's Challenge Enthusiast
    ID is provided by `ce_id`."""
    for i in range(len(list)):
        if list[i].ce_id == ce_id:
            list[i] = item
    return list


def get_grammar_str(items: list) -> str:
    """Takes in the list `input` and returns a string of their
    contents grammatically correct.\n
    Example: [a, b, c] --> 'a, b, and c'\n
    Example: [a] --> 'a'"""
    if len(items) == 2:
        grammatical_string = " and ".join(items)
    elif len(items) > 1:
        grammatical_string = ", ".join(items[:-1]) + ", and " + items[-1]
    elif items:
        grammatical_string = items[0]
    else:
        grammatical_string = ""
    return grammatical_string


def format_ce_link(ce_link: str) -> str | None:
    "Takes in a full link and returns the CE ID."

    # replace all the other stuff
    ce_id = (
        ce_link.replace("https://", "")
        .replace("www.", "")
        .replace("cedb.me", "")
        .replace("/", "")
        .replace("games", "")
        .replace("user", "")
    )

    # if it's not valid, return None
    if not (ce_id[8:9] == ce_id[13:14] == ce_id[18:19] == ce_id[23:24] == "-"):
        return None

    # else, return the id.
    return ce_id


def is_within_percentage(input: int | float, percentage: int, value: int) -> bool:
    """Checks if `input` is within `percent`% of `value`.
    Example: `is_within_percentage(10, 50, 15)` will check if 10 is within 50% of 15."""
    threshold = percentage / 100 * value
    lower_bound = value - threshold
    upper_bound = value + threshold
    return lower_bound <= input <= upper_bound
