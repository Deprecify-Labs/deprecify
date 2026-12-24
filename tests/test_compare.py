"""`deprecify compare`: reading prompts, checking answers, and the verdict."""

import json
import random
from pathlib import Path

import pytest

from deprecify.ai.budget import Budget
from deprecify.compare import verdict
from deprecify.compare.answers import Store
from deprecify.compare.ask import Asker
from deprecify.compare.checks import failures
from deprecify.compare.cost import Wallet
from deprecify.compare.engine import compare
from deprecify.compare.expect import check_expect, checked
from deprecify.compare.model import NOT_SAFE, SAFE, UNSURE, Answer, CompareError, Gone, Prompt
from deprecify.compare.plan import Plan, estimate, recording
from deprecify.compare.prompts import load, repeated
from deprecify.compare.result import summarise

PRICES = {"old": (1.0, 1.0), "new": (1.0, 1.0)}


class Fake:
    """`rule(model, id, time)` says whether an answer is right, or gives the answer itself."""

    url = "https://api.example.com/v1"

    def __init__(self, rule) -> None:
        self.rule, self.times, self.calls = rule, {}, 0

    def ask(self, body: dict) -> Answer:
        name, model = body["messages"][0]["content"], body["model"]
        time = self.times[model, name] = self.times.get((model, name), 0) + 1
        self.calls += 1
        found = self.rule(model, int(name), time)
        if isinstance(found, BaseException):
            raise found
        if isinstance(found, Answer):
            return found
        return Answer("yes" if found else "no", tokens_in=1, tokens_out=1, seconds=0.1, model=model)


class Memory(Store):
    """Keeps answers without writing them, for the tests that need thousands."""

    def add(self, key, model, prompt, answer) -> None:
        self._saved.setdefault(key, []).append(answer)


def _prompts(count: int, critical=()) -> list[Prompt]:
    return [Prompt(str(n), [{"role": "user", "content": str(n)}], {"label": "yes"},
                   critical=n in critical) for n in range(count)]  # fmt: skip


def _asker(tmp_path: Path, rule, cap: float = 100.0, store=Store) -> Asker:
    wallet = Wallet(Budget(cap, 1000.0, tmp_path / "spend.json"))
    prices = {"old": (0.0, 0.0), "new": (0.0, 0.0)} if store is Memory else PRICES
    return Asker(Fake(rule), store(tmp_path / "answers"), wallet, prices, workers=1)


def _run(
    tmp_path: Path, rule, count=100, critical=(), cap=100.0, prompts=None, store=Store, **plan
) -> dict:
    asker, made = _asker(tmp_path, rule, cap, store), Plan("old", plan.pop("new", "new"), **plan)
    rows = compare(made, prompts or _prompts(count, critical), asker)
    return summarise(made, rows, PRICES, name="t", stopped=asker.stopped)


# ---- Reading prompts --------------------------------------------------------------


def _file(tmp_path: Path, *lines: object) -> Path:
    path = tmp_path / "p.jsonl"
    text = "\n".join(line if isinstance(line, str) else json.dumps(line) for line in lines)
    path.write_text(text, encoding="utf-8")
    return path


def test_prompts_keep_every_script_and_windows_line_endings(tmp_path: Path):
    path = tmp_path / "p.jsonl"
    path.write_bytes(
        '\ufeff{"id": 7, "prompt": "émoji 🎉 مرحبا 你好"}\r\n\r\n{"prompt": "b\u2028"}\r\n'.encode()
    )
    first, second = load(path)
    assert first.id == "7" and first.messages[0]["content"] == "émoji 🎉 مرحبا 你好"
    assert second.id == "line-3"


@pytest.mark.parametrize(
    ("lines", "message"),
    [
        ((), "no prompts in"),
        (({"prompt": "a"}, "{oops"), "p.jsonl:2:"),
        (({"id": "x", "prompt": "a"}, {"id": "x", "prompt": "b"}), "'x' is also on line 1"),
        (({"prompt": "a", "expects": {}},), "unknown field 'expects'"),
        (({"prompt": "a", "expect": {"labels": "x"}},), "unknown check 'labels'"),
        (({"prompt": "a", "expect": {"json": "yes"}},), "wrong type"),
        (({"prompt": "a", "expect": {"tool": {"arguments": {}}}},), "needs a `name`"),
        (({"prompt": "a", "expect": {"contains": [""]}},), "list of texts"),
        (({"prompt": "a", "messages": []},), "either `prompt`"),
        (({"prompt": " "},), "the prompt is empty"),
        (({"messages": [{"role": "user", "content": [{"type": "image_url"}]}]},), "images"),
        (({"prompt": "a", "options": {"model": "x"}},), "can't set 'model'"),
        (({"prompt": "a", "critical": "yes"},), "true or false"),
        ((["a"],), "expected a JSON object"),
    ],
)
def test_a_bad_prompt_file_says_what_and_where(tmp_path: Path, lines, message):
    with pytest.raises(CompareError, match=message.replace("(", r"\(")):
        load(_file(tmp_path, *lines))


def test_a_file_that_is_not_utf8_or_not_there_is_a_clear_error(tmp_path: Path):
    (tmp_path / "a").write_bytes(b'{"prompt": "\xe9"}')
    with pytest.raises(CompareError, match="isn't UTF-8"):
        load(tmp_path / "a")
    with pytest.raises(CompareError, match="can't read"):
        load(tmp_path / "missing")


def test_copies_of_a_prompt_are_counted(tmp_path: Path):
    prompts = load(_file(tmp_path, {"prompt": "a"}, {"prompt": "a"}, {"prompt": "b"}))
    assert repeated(prompts) == 1


# ---- Checking answers -------------------------------------------------------------

BOOK = [{"name": "book", "arguments": '{"day": "2027-01-10", "guests": 2}'}]


@pytest.mark.parametrize(
    ("answer", "expect", "wrong"),
    [
        ('{"b": 1, "a": 2}', {"json": True, "values": {"a": 2, "b": 1}}, None),
        ('```json\n{"a": 1}\n```', {"values": {"a": 1}}, "inside a ``` block"),
        ('```json\n{"a": 1}\n```', {"values": {"a": 1}, "fenced": True}, None),
        ('Sure! {"a": 1}', {"json": True}, "not valid JSON"),
        ('{"a": 1}', {"values": {"b": 1}}, "b: missing"),
        ('{"a": [{"b": 5}]}', {"values": {"a.0.b": 5}}, None),
        ('{"a.b": 5}', {"values": {"a.b": 5}}, None),
        ("[1]", {"values": {"a": 1}}, "a: missing"),
        ('{"t": 129.50}', {"values": {"t": 129.5}}, None),
        ('{"t": "129.50"}', {"values": {"t": 129.5}}, "expected 129.5, got '129.50'"),
        ('{"t": 129.51}', {"values": {"t": 129.5}}, "got 129.51"),
        ('{"t": 129.51}', {"values": {"t": 129.5}, "tolerance": 0.02}, None),
        ('{"t": true}', {"values": {"t": 1}}, "got true"),
        ('{"t": NaN}', {"values": {"t": 1}}, "expected 1"),
        ("Refund\n", {"label": "Refund"}, None),
        ("refund", {"label": "Refund"}, "expected 'Refund'"),
        ("refund", {"label": "Refund", "ignore_case": True}, None),
        ("Order #12 is on its way", {"contains": ["#12"], "excludes": ["sorry"]}, None),
        ("Sorry", {"contains": ["#12"]}, "doesn't contain '#12'"),
        ("I'm sorry", {"excludes": ["sorry"]}, "contains 'sorry'"),
        ("", {"label": "x"}, "empty answer"),
    ],
)  # fmt: skip
def test_text_checks(answer, expect, wrong):
    check_expect(expect)
    found = failures(Answer(answer), expect)
    assert (not found) if wrong is None else wrong in found[0]


@pytest.mark.parametrize(
    ("tools", "expect", "wrong"),
    [
        (BOOK, {"name": "book", "arguments": {"guests": 2}}, None),
        (BOOK, {"name": "book", "arguments": {"guests": 3}}, "book: guests: expected 3, got 2"),
        (BOOK, {"name": "cancel"}, "expected one call to cancel, got book"),
        ([], {"name": "book"}, "got no call"),
        (BOOK * 2, {"name": "book"}, "got book, book"),
        (BOOK, None, "called book, and should have answered"),
        ([], None, None),
        ([{"name": "book", "arguments": "{"}], {"name": "book"}, "aren't valid JSON"),
    ],
)
def test_tool_calls(tools, expect, wrong):
    found = failures(Answer("ok", tools), {"tool": expect})
    assert (not found) if wrong is None else wrong in found[0]


def test_refusals_and_cut_off_answers_fail_and_say_why():
    assert failures(Answer("I can't", refused=True), {}) == ["refused to answer"]
    assert "cut off" in failures(Answer('{"a":', finish="length"), {"json": True})[0]


def test_settings_alone_do_not_say_what_is_right():
    assert not checked({"ignore_case": True, "json": False}) and checked({"tool": None})


# ---- The verdict ------------------------------------------------------------------


def test_the_same_model_twice_is_never_unsafe(tmp_path: Path):
    for seed in range(20):
        dice = random.Random(seed)
        found = _run(
            tmp_path / str(seed), lambda *_, d=dice: d.random() < 0.97, new="old", store=Memory
        )
        assert found["verdict"] in (SAFE, UNSURE), seed
        assert found["items"][0]["old"]["runs"] == found["items"][0]["new"]["runs"] == 3


def test_a_perfect_match_is_safe_and_says_what_could_be_missed(tmp_path: Path):
    found = _run(tmp_path, lambda *_: True, 200)
    assert found["verdict"] == SAFE and found["could_miss"] == pytest.approx(0.0149, abs=1e-3)


@pytest.mark.parametrize(
    ("count", "expected"), [(1, UNSURE), (20, UNSURE), (58, UNSURE), (59, SAFE)]
)
def test_too_few_prompts_are_never_safe(tmp_path: Path, count, expected):
    found = _run(tmp_path, lambda *_: True, count)
    assert found["verdict"] == expected
    assert expected == SAFE or "use at least 59" in found["reasons"][0]


def test_one_broken_prompt_is_found_even_when_the_average_goes_up(tmp_path: Path):
    def rule(model, n, time):
        return n != 50 if model == "new" else n >= 10  # ten better, one broken

    found = _run(tmp_path, rule)
    assert found["verdict"] == NOT_SAFE and found["difference"] > 0
    assert [i["id"] for i in found["items"] if i["state"] == "broke"] == ["50"]
    assert sum(i["state"] == "better" for i in found["items"]) == 10


def test_an_unlucky_prompt_passes_when_run_again(tmp_path: Path):
    found = _run(tmp_path, lambda m, n, time: not (m == "new" and n == 5 and time <= 2))
    assert found["verdict"] == SAFE
    assert any("1 more looked broken" in note for note in found["notes"])


def test_a_critical_prompt_needs_less_to_count(tmp_path: Path):
    def rule(model, n, time):
        return not (model == "new" and n == 5 and time in (1, 4, 5, 6))  # wrong half the time

    assert _run(tmp_path / "a", rule)["verdict"] == SAFE
    assert _run(tmp_path / "b", rule, critical=(5,))["verdict"] == NOT_SAFE


def test_a_wide_drop_is_unsafe_without_running_everything_again(tmp_path: Path):
    asker = _asker(tmp_path, lambda m, n, time: m == "old" or n % 2 == 0)
    rows = compare(Plan("old", "new"), _prompts(200), asker)
    assert sum(r.again is not None for r in rows) == 20  # a tenth, not all 100
    assert verdict.decide(rows, 0.05)[0] == NOT_SAFE


def test_a_weak_old_model_is_pointed_out(tmp_path: Path):
    found = _run(tmp_path, lambda m, n, time: n % 2 == 0)
    assert any("itself passes only 50%" in note for note in found["notes"])


def test_prompts_without_expect_get_no_verdict(tmp_path: Path):
    prompts = [Prompt(str(n), [{"role": "user", "content": str(n)}]) for n in range(100)]
    found = _run(tmp_path, lambda *_: True, prompts=prompts)
    assert found["verdict"] == UNSURE and "add `expect`" in found["reasons"][0]
    assert found["items"][0]["new"]["answer"] == "yes"  # still shown side by side


def test_calls_that_fail_say_nothing_about_the_model(tmp_path: Path):
    down = Answer(error="api answered HTTP 503")
    found = _run(tmp_path, lambda m, n, time: down if n < 10 else True)
    assert (
        found["verdict"] == UNSURE and "10 of 100 prompts couldn't be compared" in found["reasons"]
    )
    assert not any(i["state"] == "broke" for i in found["items"])


def test_our_own_length_limit_is_not_held_against_a_model(tmp_path: Path):
    cut = Answer("ye", finish="length")
    ours = _run(tmp_path / "a", lambda m, n, time: cut if m == "new" else True)
    assert ours["verdict"] == UNSURE and "reached --max-tokens" in " ".join(ours["notes"])
    theirs = _run(tmp_path / "b", lambda m, n, time: cut if m == "new" else True,
                  new_set={"max_tokens": 5})  # fmt: skip
    assert theirs["verdict"] == NOT_SAFE


def test_planted_breaks_are_caught_as_often_as_the_simulation_says(tmp_path: Path):
    """3% of 200 prompts break: the rule should notice at least 95 times in 100."""
    caught = 0
    for seed in range(40):
        dice = random.Random(seed)
        broken = {n for n in range(200) if dice.random() < 0.03} or {0}

        def rule(model, n, time, d=dice, b=broken):
            return d.random() < (0.1 if model == "new" and n in b else 0.96)

        caught += _run(tmp_path / str(seed), rule, 200, store=Memory)["verdict"] == NOT_SAFE
    assert caught >= 37


# ---- Saved answers ----------------------------------------------------------------


def test_saved_answers_are_free_and_give_the_same_verdict(tmp_path: Path):
    dice = random.Random(1)
    first = _run(tmp_path, lambda *_: dice.random() < 0.9)
    again = _run(tmp_path, lambda *_: AssertionError("asked again"))
    for found in (first, again):
        found.pop("date")
    assert first == again


def test_a_changed_prompt_or_setting_never_uses_an_old_answer(tmp_path: Path):
    _run(tmp_path, lambda *_: True, 5)
    asker, plan = _asker(tmp_path, lambda *_: True), Plan("old", "new", new_set={"temperature": 0})
    calls, _ = asker.most([w for w in recording(plan, _prompts(5), asker.api.url)])
    assert calls == 5 * 5  # three of the eight runs are saved
    compare(plan, _prompts(5), asker)
    assert asker.api.calls == 15  # only the new model's settings changed


def test_a_run_that_stopped_part_way_carries_on(tmp_path: Path):
    def broken(model, n, time):
        return KeyboardInterrupt() if n == 3 else True

    with pytest.raises(KeyboardInterrupt):
        _asker_run(tmp_path, broken)
    files = list((tmp_path / "answers").glob("*.jsonl"))
    saved = sum(len(path.read_text(encoding="utf-8").splitlines()) for path in files)
    path = files[0]
    path.write_text(path.read_text(encoding="utf-8") + '{"request": "cut o', encoding="utf-8")
    asker = _asker(tmp_path, lambda *_: True)
    compare(Plan("old", "new"), _prompts(5), asker)
    assert 0 < saved < 30 and asker.api.calls == 30 - saved
    assert (tmp_path / "answers" / ".gitignore").read_text(encoding="utf-8") == "*\n"


def _asker_run(tmp_path: Path, rule):
    return compare(Plan("old", "new"), _prompts(5), _asker(tmp_path, rule))


def test_a_retired_model_is_compared_from_its_saved_answers(tmp_path: Path):
    asker = _asker(tmp_path, lambda *_: True)
    asker.gather(recording(Plan("old", "old"), _prompts(100), asker.api.url))
    assert asker.api.calls == 800

    def rule(model, n, time):
        return Gone("gone") if model == "old" else n != 7

    assert _run(tmp_path, rule)["verdict"] == NOT_SAFE  # the re-run used saved answers too


def test_a_retired_model_with_too_few_answers_is_unsure(tmp_path: Path):
    _run(tmp_path, lambda *_: True)  # three answers each

    def rule(model, n, time):
        return Gone("api doesn't serve old") if model == "old" else False

    for path in (tmp_path / "answers").glob("new.jsonl"):
        path.unlink()
    asker = _asker(tmp_path, rule)
    prompts = _prompts(100)
    asker.api.rule = lambda m, n, time: Gone("api doesn't serve old") if m == "old" else n != 7
    rows = compare(Plan("old", "new"), prompts, asker)
    name, why = verdict.decide(rows, 0.05, asker.stopped)
    assert name == UNSURE and "doesn't serve old" in why[0] and "1 did worse" in why[1]


# ---- Money ------------------------------------------------------------------------


def test_spending_stops_before_the_limit_and_is_never_safe(tmp_path: Path):
    big = Answer("yes", tokens_in=100, tokens_out=1000)
    asker = _asker(tmp_path, lambda *_: big, cap=0.05)
    rows = compare(Plan("old", "new"), _prompts(100), asker)
    assert 0 < asker.wallet.spent <= 0.05
    name, why = verdict.decide(rows, 0.05, asker.stopped)
    assert name == UNSURE and "spending limit" in why[0]


def test_the_estimate_covers_the_worst_that_can_happen(tmp_path: Path):
    worst = Answer("no", tokens_in=100, tokens_out=1000)
    asker = _asker(tmp_path, lambda m, n, time: True if m == "old" else worst)
    calls, cost = estimate(Plan("old", "new"), _prompts(30), asker)
    compare(Plan("old", "new"), _prompts(30), asker)
    assert asker.api.calls == calls == 30 * 6 + 10 * 10
    assert asker.wallet.spent < cost


def test_a_model_with_no_known_price_is_not_called(tmp_path: Path):
    with pytest.raises(CompareError, match="--price other=IN,OUT"):
        _run(tmp_path, lambda *_: True, new="other")
