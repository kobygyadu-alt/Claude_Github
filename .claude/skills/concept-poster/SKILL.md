---
name: concept-poster
description: Turn a message into a photographic concept poster where the client's own material becomes the idea, by writing prompts for an image generator, inspecting the images that come back, then setting real type and logo over them. Use for New Year, launch, campaign and product posters for Irie's Cuisine, Koy Apparel, Koy Lens, Legon SDA Church or any client, when the user sends reference posters to learn from, or when they return with generated images to be designed.
---

# Concept poster

The picture is generated. The words, logo and layout never are.

Read first: `references/clients.md` for the client, and `references/new-year-study.md` for how this kind of poster works. The complete stage-by-stage instructions are in `references/master-prompt.md`: follow them. General taste rules live in `design-studio`.

**Weekly Legon Bible Study or prayer meeting? Use `legon-flyer`.** A concept image can still join it, faded into the paper, through the `backdrop` field.

## The loop
1. **Brief.** Ask for missing facts in one message.
2. **Idea.** Material x action x message shape. Twelve, cut to three, recommend one. The user chooses. If `clients.md` already has a concept that fits, offer it.
3. **Prompts.** Hero, parts and field. Give them in copyable blocks, with likely faults.
4. **Stop until images arrive.** If an image generator is connected, say what it costs and ask before using it.
5. **Inspect.** Open every image. USE, REPAIR or REGENERATE. Three rounds at most.
6. **Compose.** Copy `scripts/example.mjs` beside the pictures, lay out feed and status separately, then run:
   `NODE_PATH=$(npm root -g) node .claude/skills/concept-poster/scripts/compose.mjs <posters.mjs>`
   It warns when text is too faint, too small, outside the safe area or touching a logo. It cannot see text or logos crossing an object in the picture, so look for that yourself.
   **Make the words part of the picture.** Type on top of a photograph is only a 7. Give each poster one of these:
   - **Behind:** letters stand behind the subject (`studio.py cutout`, layered with `html` in the posters file). Keep every word readable; hide feet of letters, not faces.
   - **Made of it:** letters take the material, such as `studio.py stitch` for cloth, or a shadow, or safelight.
   - **Behaves like it:** blurred for out of focus, stepped tones for a test strip, rising with `studio.py steam`.
   - **On a surface:** set in the perspective of a wall, page or lens ring with `matrix3d` or `textPath`.
   Then `studio.py upscale` the picture first, export with `dpr: 4` for a 4320 px file, and inspect crops at actual pixels: hands, sleeves, labels, cut-out edges.
7. **Judge.** Look at each file at full size and as a thumbnail. Reach 8 or stop after three rounds and say what is weak.
8. **Learn.** Add the working prompt to `clients.md` and one or two lines to `design-studio/references/learning-log.md`.

## Never
- Reuse a reference's scene, wording or lettering.
- Ask the image model for headlines, contact details or logos.
- Show invented food, clothing or people as the client's own. Use their photographs as references.
- Commit client photographs, generated images of real people, or private details: this repository is public. Name such files `private-...`.
