"""UI-3: colours and sizes come from the one file of named values."""

import re
from collections.abc import Iterator

from checks.context import Context
from checks.problem import Problem
from checks.settings import PROJECT_TOKENS, TOKENS
from checks.source import SCRIPTS, STYLES, line_of, pieces, without_comments

RULE = "UI-3"

NAMED = (
    "aliceblue antiquewhite aqua aquamarine azure beige bisque black blanchedalmond blue blueviolet brown "
    + "burlywood cadetblue chartreuse chocolate coral cornflowerblue cornsilk crimson cyan darkblue "
    + "darkcyan darkgoldenrod darkgray darkgreen darkgrey darkkhaki darkmagenta darkolivegreen darkorange "
    + "darkorchid darkred darksalmon darkseagreen darkslateblue darkslategray darkslategrey darkturquoise "
    + "darkviolet deeppink deepskyblue dimgray dimgrey dodgerblue firebrick floralwhite forestgreen fuchsia "
    + "gainsboro ghostwhite gold goldenrod gray green greenyellow grey honeydew hotpink indianred indigo "
    + "ivory khaki lavender lavenderblush lawngreen lemonchiffon lightblue lightcoral lightcyan "
    + "lightgoldenrodyellow lightgray lightgreen lightgrey lightpink lightsalmon lightseagreen lightskyblue "
    + "lightslategray lightslategrey lightsteelblue lightyellow lime limegreen linen magenta maroon "
    + "mediumaquamarine mediumblue mediumorchid mediumpurple mediumseagreen mediumslateblue "
    + "mediumspringgreen mediumturquoise mediumvioletred midnightblue mintcream mistyrose moccasin "
    + "navajowhite navy oldlace olive olivedrab orange orangered orchid palegoldenrod palegreen "
    + "paleturquoise palevioletred papayawhip peachpuff peru pink plum powderblue purple rebeccapurple red "
    + "rosybrown royalblue saddlebrown salmon sandybrown seagreen seashell sienna silver skyblue slateblue "
    + "slategray slategrey snow springgreen steelblue tan teal thistle tomato turquoise violet wheat white "
    + "whitesmoke yellow yellowgreen"
).split()

# `{` ends a selector such as `a:hover`, so only a declaration is followed by `;` or `}`.
DECLARATION = re.compile(r"(?<![\w-])[\w-]+\s*:(?P<value>[^;{}]*)(?=[;}])")
NAMES_OF_VALUES = re.compile(r"--[\w-]+|url\([^)]*\)")
COLOUR = r"(?<![\w&/])#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})(?![\w-])"
FUNCTION = r"(?<![\w-])(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch|color|device-cmyk)\("
# A length that is not 0. `%`, `fr` and the parts of the window say a share and no size.
LENGTH = r"(?<![\w#.])(?!0*\.?0+[a-z])(?:\d*\.)?\d+(?:px|rem|em|ex|ch|lh|rlh|cm|mm|q|in|pt|pc)(?![\w-])"
IN_STYLE = re.compile(rf"{COLOUR}|{FUNCTION}|{LENGTH}|(?<![\w-])(?:{'|'.join(NAMED)})(?![\w-])", re.IGNORECASE)
IN_SCRIPT = re.compile(rf"{COLOUR}|{FUNCTION}|{LENGTH}")
# A drawing takes its colour from its surroundings, or from a named value.
PAINT = re.compile(
    r"""\b(?:fill|stroke|stopColor)\s*=\s*\{?\s*(?P<quote>["'`])"""
    + r"""(?!(?:none|currentColor)(?P=quote)|url\(|var\()(?P<value>.*?)(?P=quote)"""
)
# Styles that would come in without the `style` that the linter sees.
AROUND = (
    (re.compile(r"<style[\s/>]"), "A <style> element writes styles outside the style sheets."),
    (re.compile(r"\.\.\.\s*\{[^{}]*\bstyle\b"), "This puts a style in a spread. A screen sets no style."),
)


def _message(value: str) -> str:
    return f"{value} is written out here. Give it a name in {TOKENS}, or in the tokens of a project, and use the name."


def _in_style(path: str, text: str) -> Iterator[Problem]:
    code = without_comments(path, text)
    for declaration in DECLARATION.finditer(code):
        value = NAMES_OF_VALUES.sub("", declaration["value"])
        for found in IN_STYLE.finditer(value):
            yield Problem(path, line_of(code, declaration.start("value")), RULE, _message(found[0]))


def _in_script(path: str, text: str) -> Iterator[Problem]:
    for piece in pieces(path, text):
        if piece.kind == "string":
            for found in IN_SCRIPT.finditer(piece.text):
                yield Problem(path, piece.line, RULE, _message(found[0]))
    for found in PAINT.finditer(text):
        yield Problem(path, line_of(text, found.start()), RULE, _message(found["value"]))
    code = without_comments(path, text)
    for form, message in AROUND:
        for found in form.finditer(code):
            yield Problem(path, line_of(code, found.start()), RULE, message)


def check(context: Context) -> Iterator[Problem]:
    """Refuse a colour or size outside the file of named values. Tests may name what they expect."""
    for path, text in context.tree.ours(*SCRIPTS, *STYLES):
        if path == TOKENS or PROJECT_TOKENS.fullmatch(path) or "/tests/" in path:
            continue
        yield from (_in_style if path.endswith(STYLES) else _in_script)(path, text)
