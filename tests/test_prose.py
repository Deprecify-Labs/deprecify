"""A model ID in a Python comment or docstring describes it; only one in code uses it."""

from __future__ import annotations

from deprecify.deprecations.literals import LiteralFinder
from deprecify.deprecations.prose import inside, spans

SOURCE = '''"""A chat helper. Defaults to "gpt-4o"."""
import openai


class Bot:
    """Talks to "gpt-4o" by default."""

    def reply(self, text):
        # Was "gpt-4o" before the move.
        """A string standing on its own after a comment is prose too."""
        model = "gpt-4o"  # "gpt-4o" here is a comment
        pick = ("#", "gpt-4o")  # the "#" in a string starts no comment
        return openai.OpenAI().chat.completions.create(model="gpt-4o", messages=[])
'''


def found(source: str, language: str = "Python") -> list[int]:
    finder = LiteralFinder({"gpt-4o"})
    finder(source, "bot.py", language)
    return [site.line for _, _, site in finder.sites]


def test_model_ids_in_comments_and_docstrings_are_skipped():
    assert found(SOURCE) == [11, 12, 13]


def test_the_same_text_counts_in_other_languages():
    # JavaScript and Java comments are still read: only Python's tokenizer is used.
    assert found('// "gpt-4o"\nconst m = "gpt-4o";\n', "JavaScript") == [1, 2]


def test_a_file_that_doesnt_tokenize_is_read_as_before():
    broken = 'x = """unterminated\nmodel = "gpt-4o"\n'
    assert spans(broken) == []
    assert found(broken) == [2]


def test_inside_finds_the_range_a_position_falls_in():
    ranges = [(0, 5), (10, 20)]
    assert inside(ranges, 0) and inside(ranges, 15)
    assert not inside(ranges, 5) and not inside(ranges, 25) and not inside([], 3)
