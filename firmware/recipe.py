# The brew recipe: James Hoffmann's Ultimate AeroPress (11 g / 200 g / 3:00).
# Mirrors RECIPE in public/app.js. Times are in seconds from the start of the brew.
#
# This file has no hardware code in it, so it runs on your computer and on the Pico.

DOSE_G = 11
WATER_G = 200

# Each step is a dict: a name, when it starts and ends, and what to do.
# Step text is short because the OLED is only 128 pixels wide (about 16 characters).
STEPS = [
    {"name": "Pour",   "start": 0,   "end": 10,  "do": "All 200 g in"},
    {"name": "Cap it", "start": 10,  "end": 15,  "do": "Plunger in 1 cm"},
    {"name": "Steep",  "start": 15,  "end": 120, "do": "Hands off"},
    {"name": "Swirl",  "start": 120, "end": 130, "do": "Gentle swirl"},
    {"name": "Settle", "start": 130, "end": 150, "do": "Let it settle"},
    {"name": "Press",  "start": 150, "end": 180, "do": "Press gently"},
]

# Total brew time: the end of the last step. [-1] means "last item in the list".
TOTAL = STEPS[-1]["end"]


def step_index_at(seconds):
    """Return the index (0, 1, 2, ...) of the step that is active at `seconds`.

    Once the brew is over (seconds >= TOTAL), return len(STEPS), meaning "done".

    YOUR TURN: replace the line below. Pseudocode is fine to send me first.
    """
    raise NotImplementedError("step_index_at isn't written yet")
