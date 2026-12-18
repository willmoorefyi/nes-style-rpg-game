# Gemini: the black mage's battle walk (walk spec rev 8.1, pilot)

This runs in a new chat at gemini.google.com. The old "Black Mage Sprites" chat holds the shuffle walks of rev 4, and W1 says no walk frame may be shown to a walk request. Save the results into `out/`.

## 1. The walk sheet

Attach `1_hero.png`, `2_staff.png`, `3_sheet1.png` and `4_walk_model.png`, then paste the prompt below:

> Image 1 is my pixel-art hero, a black mage: this is how he looks (he holds a short wand there). Image 2 is his long wooden staff. Image 3 is a sheet of him already drawn with the staff, in the pixel style, size and three-quarter angle to keep. Image 4 is a walk pose model: a grey mannequin in four labelled boxes, with each pose written under its box.
>
> Draw the black mage walking: one picture with four boxes in a 2 x 2 grid, laid out exactly like image 4 (CONTACT 1 and PASS 1 on top, CONTACT 2 and PASS 2 below), each figure the same size and in the same place as the mannequin in its box, its feet on the box's ground line.
>
> These are four different moments of one walking step. Every box is a different pose: copy the grey mannequin's pose in each box exactly, its legs, arms and body height. Do not reuse one drawing for another box.
>
> 1. CONTACT: his LEFT leg (nearest the viewer) a full stride forward, heel down; his RIGHT leg behind, heel up, toe on the ground. Left arm swung back. Both feet on the ground line; legs apart, so his head and shoulders are lower than in boxes 2 and 4.
> 2. PASSING: standing on his straight LEFT leg, foot flat on the ground line; his RIGHT knee bent forward, right foot lifted off the ground, passing the left ankle. Left arm at his side. Because the standing leg is straight, his head and shoulders are higher than in boxes 1 and 3; his standing foot stays on the ground line.
> 3. CONTACT: his RIGHT leg (far side) a full stride forward, heel down; his LEFT leg behind, heel up, toe on the ground. Left arm swung forward. Both feet on the ground line; legs apart, so his head and shoulders are lower than in boxes 2 and 4.
> 4. PASSING: standing on his straight RIGHT leg, foot flat on the ground line; his LEFT knee bent forward, left foot lifted off the ground, passing the right ankle. Left arm at his side. Because the standing leg is straight, his head and shoulders are higher than in boxes 1 and 3; his standing foot stays on the ground line.
>
> The grey mannequin is only a pose diagram: draw the character from images 1 to 3 in their own colours, at the same three-quarter angle as image 3. While walking he holds the staff in his RIGHT hand only, upright beside him with its foot off the ground (not across his body in both hands), in all four boxes; his other arm swings freely. The robe swings with the legs; both boots show below the hem in every box, the lifted boot too. His far leg, far boot and far arm are a little darker, in shadow, partly behind the body.
>
> Draw it as crisp pixel art on a flat pure magenta (#FF00FF) background. No shadow under him, no box lines, no ground line, no text or labels: only the character on the plain magenta background.

Save it as `out/walk-1.png`.

## 2. The weapon marker copy (same chat)

> Make a copy of that last image with one change only: paint the whole staff flat pure green (#00FF00). Change nothing else.

Save it as `out/walk-1-marker.png`.

## 3. The gate and the GIF

    python3 -I ~/personal/terminal-fantasy-tools/packs/walk_check.py --drawn out/walk-1.png --weapon-marker out/walk-1-marker.png --layout gate_layout.json
    python3 -I ~/personal/terminal-fantasy-tools/packs/walk_check.py --gif out/walk-1.png out/gif-1 --approved ~/personal/ff-game/assets-src/gen/approved/black_mage/battle.png --weapon-marker out/walk-1-marker.png --layout gate_layout.json [--fail]

A failed try gets one fix-up message built from the gate's fix lines (W6), saved as `walk-2`, then `walk-3`.
