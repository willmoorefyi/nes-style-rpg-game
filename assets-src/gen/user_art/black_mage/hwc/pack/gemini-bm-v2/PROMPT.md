# Gemini v2: the black mage's full key set, staff then green rod

Run everything in **one chat** at gemini.google.com (Nano Banana), so the hero stays the same from sheet to sheet. Save every result into `out/` under the name given: 6 images, plus any fix-ups.

What changed from v1:

- Image 1 shows his look only, with no DOWN and no old KNEEL to copy.
- Each sheet has a pose model drawn in every box (the monk; the white mage for CHANT B), with the pose written under the box. WALK B and RUN B have no model (the pose model repeats the same leg), only a note asking for the other leg forward.
- Each sheet is followed by an edit that swaps the staff for a flat green rod, so any weapon can be put in later.

## 1. Sheet 1 with the staff

Attach `1_hero.png`, `2_staff.png`, `3_style.png` and `4_sheet1_poses.png`, then paste:

> Image 1 is my pixel-art hero, a black mage: this is how he looks (he holds a short wand there). Image 2 is a long wooden staff. Image 3 shows the drawing style these sprites use (another character, for style only). Image 4 is a pose model: another character drawn in nine labelled boxes, with each pose written under its box.
>
> Draw the black mage from image 1 in each box of image 4. Copy the model's body position exactly and follow the note under the box, but give him his own look, colours and pixel style; take nothing from the model but the pose. Keep each figure the same size and position as the model in its box, with the feet on the box's ground line. In every pose he holds the staff from image 2 instead of the wand: full length, his fingers wrapped round the shaft, always in the same hand. Adjust his arms so he holds a long, heavy staff naturally. In DOWN he lies flat on his front and the staff lies on the ground.
>
> Draw it as crisp pixel art on a flat pure magenta (#FF00FF) background, with no text, boxes, lines or effects.

Save the result as `out/s1-staff.png`.

If a pose is wrong, reply: "Keep everything else exactly the same, but redo the `{BOX}` figure: `{what is wrong}`." Save each fix-up as `out/s1-staff-2.png`, `out/s1-staff-3.png` and so on, at most three tries.

## 2. Sheet 1 with the green rod (same chat)

> Now make a copy of that last image with one change only: in every figure, replace the staff with a perfectly straight, flat pure green (#00FF00) rod of exactly the same length, position and angle, about 2 pixels thick, with no outline or shading. Make its head end (the staff's top) pure cyan (#00FFFF). The fingers stay drawn over the rod, exactly as they were over the staff. Change nothing else: the same figures, poses, colours and background, pixel for pixel.

Save the result as `out/s1-rod.png`.

## 3. Sheet 2 (same chat)

Attach `4_sheet2_poses.png`, then paste:

> Draw the same black mage you drew above, at the same size and in the same style, holding the same staff. Image 4 is now a new pose model with eight boxes. Draw him in each box exactly as before: the model's body position and the note under each box, the staff in the same hand with his fingers wrapped round it. Use a flat pure magenta background, with no text, boxes or effects.

Save it as `out/s2-staff.png`. Then send the rod prompt from step 2 again, and save that as `out/s2-rod.png`.

## 4. Sheet 3, the attack (same chat)

Attach `4_sheet3_poses.png`, then send the sheet 2 prompt with "eight boxes" changed to "three boxes: a staff swing". Save it as `out/s3-staff.png`. Then send the rod prompt again, and save that as `out/s3-rod.png`.

## After

When the files are in `out/`, tell me. I'll cut them to the game's pixel grid and measure where each rod is gripped, its angle, and whether it is in front of or behind the body. Then I'll build the side-by-side of pass HW, the dowel method, Gemini v1 A and Gemini v2, with GIFs, showing both the drawn staff and the game's own staff sprite put in from the rod.
