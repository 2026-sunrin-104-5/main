# Aligned title menu hover wood

Mode: built-in `image_gen.imagegen` image editing.

Reference: `Unity/Assets/Resources/Menu/Title.png` (unchanged original title).

Generated asset: `Unity/Assets/Resources/Menu/AlignedHoverWood.png`.

Only the generated wood is used at runtime. The title illustration, board outlines, and printed word coordinates come from the original title bitmap. `MenuLettering.cs` extracts that bitmap's lettering and `AlignedHoverBlit.shader` samples it independently of the wood transform; hover never re-typesets or repositions a word.

Subsequent NEW GAME typography revision: that sign now uses the dedicated sprite documented in `new-game-lettering.md`. The other three signs continue to use the original bitmap lettering.

## Final generation prompt

Use case: precise-object-edit. Asset type: hover-state wood layer for an existing illustrated game title menu. Input image is the EXACT EDIT TARGET and layout reference. Preserve the same wide aspect ratio, camera framing, background, sunset, logo, people and all geometry. Change ONLY the four wooden menu boards in the upper-left: recolor their wooden front surfaces to a rich luminous golden yellow with subtle painted grain and hand-inked weathered edges, like warm yellow highlighted wood. CRITICAL: keep each board's exact original corner positions, perspective, silhouette, dimensions and spacing. Remove the words NEW GAME, CONTINUE, SETTINGS and QUIT from the four wooden boards, replacing those printed letters with clean continuous yellow wooden grain. The boards must be completely BLANK, with no lettering or symbols, since the application will composite the original lettering at its exact pixel positions as a separate layer. Do not move, enlarge or straighten any board. Do not add pegs, posts, screws, objects or new effects. Preserve every part outside those board front faces. No replacement title, no new text, no mockup borders. Match the reference's comic-book ink and painted texture. Return one full-canvas edited menu image aligned to the reference.
