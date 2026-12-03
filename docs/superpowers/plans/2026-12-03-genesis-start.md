# Genesis Startup Implementation Plan
> Execute locally with superpowers:executing-plans.

1. Extend the generated-game startup test to check Genesis home and secondary cards and stable mode IDs; run it against the current game and observe failure.
2. Add a focused CI transform after game_modes.py for page layout, highlighting and input routing. Preserve the existing controller bindings, desktop numeric shortcuts and mode implementations.
3. Run the complete local Godot import and startup check; compare workflow and generated source. Share the result on a separate GitHub branch for a Quest build, without overwriting an existing release.
