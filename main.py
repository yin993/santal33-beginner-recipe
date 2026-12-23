#!/usr/bin/env python3
"""Santal 33 at the Kitchen Table: a beginner's recipe, 100 g batch.

Beginner-friendly means few materials and forgiving weights, but the
arithmetic still has to be exact: the program stores every weight,
proves the fragrance oils total 12 g and the batch totals 100 g,
then publishes entry.txt atomically and reads it back.
"""

import os
import tempfile

# (material, grams) for one 100 g batch at 12% fragrance.
MATERIALS = [
    ("sandalwood oil", 5.0),
    ("cedarwood oil", 2.5),
    ("Iso E Super (soft woody booster)", 1.0),
    ("ambrette seed oil (musky warmth)", 1.0),
    ("cardamom oil", 0.8),
    ("orris/iris butter", 0.7),
    ("violet leaf absolute", 0.5),
    ("leather accord", 0.5),
]
ALCOHOL_G = 88.0  # perfumer's alcohol (or 190-proof ethanol)

RECIPE = """Santal 33 at the Kitchen Table — beginner batch, 100 g
Needs a 0.1 g scale, glass bottle, funnel, labels. Cosmetic-grade oils only.
Sandalwood oil 5.0 g; cedarwood oil 2.5 g
Iso E Super 1.0 g; ambrette seed oil 1.0 g
Cardamom oil 0.8 g; orris/iris butter 0.7 g
Violet leaf absolute 0.5 g; leather accord 0.5 g
Perfumer's alcohol 88.0 g (oils 12.0 g = 12%, a gentle eau de parfum)

1. Bottle on scale, tare. Add oils heaviest first, taring after each; warm iris butter in your hand so it pours.
2. Add alcohol slowly via funnel. Cap, roll gently one minute.
3. Label with date. Cure 4 weeks cool and dark: roll daily week one, then weekly. Harsh at first, creamy-woody after resting.
4. Decant to a spray bottle, leaving sediment behind.

WARNING — patch test first: one spray on inner elbow, wait 24-48 hours. Do not use if skin gets red, itchy or sore. Keep from eyes, broken skin, children, flames; never drink it.
Warm sandalwood-cedar, a green cardamom-violet opening, soft leathery dry-down."""


def check_weights() -> None:
    """Prove the oils total 12 g and the batch totals 100 g."""
    oils = sum(g for _, g in MATERIALS)
    if round(oils, 1) != 12.0:
        raise ValueError(f"fragrance oils total {oils:.1f} g, expected 12.0 g")
    batch = oils + ALCOHOL_G
    if round(batch, 1) != 100.0:
        raise ValueError(f"batch totals {batch:.1f} g, expected 100.0 g")


def validate(text: str) -> str:
    """Return the recipe unchanged, or raise if it breaks the gate."""
    if not 1 <= len(text) <= 1000:
        raise ValueError(f"recipe is {len(text)} characters, gate is 1-1000")
    if not text.strip():
        raise ValueError("recipe is only whitespace")
    return text


def write_atomically(directory: str, name: str, text: str) -> str:
    """Write text to directory/name via a temp file + rename."""
    os.makedirs(directory, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
        os.chmod(tmp_path, 0o644)
        final_path = os.path.join(directory, name)
        os.replace(tmp_path, final_path)
        return final_path
    except BaseException:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise


def main() -> None:
    check_weights()
    recipe = validate(RECIPE)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    written = write_atomically(out_dir, "entry.txt", recipe)
    with open(written, "rb") as handle:
        if handle.read() != recipe.encode("utf-8"):
            raise ValueError(f"{written} does not contain the validated recipe")


if __name__ == "__main__":
    main()
