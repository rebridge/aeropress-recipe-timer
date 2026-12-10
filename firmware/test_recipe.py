# Tests for recipe.py. Run on your computer from the firmware/ folder:
#
#     python3 test_recipe.py
#
# Each test_ function checks one thing with `assert`. If an assert is false,
# Python stops and shows which line failed.

from recipe import STEPS, TOTAL, step_index_at


def test_steps_are_back_to_back():
    # Each step should start exactly where the previous one ended. No gaps, no overlaps.
    for i in range(1, len(STEPS)):
        assert STEPS[i]["start"] == STEPS[i - 1]["end"], STEPS[i]["name"]


def test_total_is_three_minutes():
    assert TOTAL == 180


def test_first_second_is_pour():
    assert step_index_at(0) == 0


def test_middle_of_steep():
    assert STEPS[step_index_at(60)]["name"] == "Steep"


def test_boundary_belongs_to_the_next_step():
    # At exactly 10 s, Pour is over and Cap it has begun.
    assert step_index_at(9.99) == 0
    assert step_index_at(10) == 1


def test_last_moment_is_press():
    assert STEPS[step_index_at(179.9)]["name"] == "Press"


def test_done_after_total():
    assert step_index_at(180) == len(STEPS)
    assert step_index_at(500) == len(STEPS)


# A tiny test runner: finds every function whose name starts with test_ and runs it.
if __name__ == "__main__":
    tests = [(name, fn) for name, fn in sorted(globals().items()) if name.startswith("test_")]
    failed = 0
    for name, fn in tests:
        try:
            fn()
            print("PASS", name)
        except Exception as e:
            failed += 1
            print("FAIL", name, "-", type(e).__name__, e)
    print(f"\n{len(tests) - failed}/{len(tests)} passed")
