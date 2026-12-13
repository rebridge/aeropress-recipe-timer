# recipe.py: James Hoffmann's Ultimate AeroPress (same steps as public/app.js).
# Each step is (name, start_s, end_s, hint). Hints fit one 16-character screen line.

ULTIMATE = {
    "name": "Ultimate",
    "dose": 11,       # grams of coffee
    "water": 200,     # grams of water
    "pour": 0,        # index of the step that shows a live "pour to ~N g" target
    "steps": [
        ("Pour",   0,   10,  "All 200 g, fast"),
        ("Cap it", 10,  15,  "Plunger in 1 cm"),
        ("Steep",  15,  120, "Hands off"),
        ("Swirl",  120, 130, "Gentle swirl"),
        ("Settle", 130, 150, "Let it settle"),
        ("Press",  150, 180, "Slow and steady"),
    ],
}
