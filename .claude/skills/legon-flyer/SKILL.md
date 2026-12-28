---
name: legon-flyer
description: Make a finished Bible Study flyer and WhatsApp status for Legon Seventh-day Adventist Church from a topic, date, venue and speaker, in the approved house style (ribbon, gold tab, soft waves). Use for any weekly Bible study, guest speaker or panel flyer, or to change the date, speaker, photo or wording of one.
---

# Legon flyer

One command makes everything. The design is already approved, so do not redesign, critique or read the source files.

1. Write `church-templates/briefs/private-<yyyy-mm-dd>.json` (copy the shape of `briefs/example.json`):

| Field | Notes |
|---|---|
| `headline` | 1 to 3 lines holding only the big words: `["Begin", "Word"]` |
| `tab` | The small linking words, read between the last two lines: `"with the"`. `""` for none |
| `scripture`, `verse`, `study` | Reference; the verse with `\n` at natural pauses; the line under it, e.g. `"John 1:1 (KJV). We’ll study verses 1–14."` |
| `date` | `2027-01-03`. The weekday is worked out |
| `time`, `venue`, `venueNote` | Keep `venueNote` short |
| `link` | Makes the QR code. Omit if none |
| `speakers` | 0 to 3 of `{name, role, photo}`. Any photo works: the background is removed and faces are matched |
| `layout` | One speaker: `behind`, `tucked`, `panel`, `byline` (weak photos). Two or three: `cards`, `prints` |
| `event` | `"prayer"` makes the Prayer Meeting sister: braided cord (Ecclesiastes 4:12), PRAYER MEETING badge and light streaks. Leave out for Bible Study |
| `photoTone`, `fade`, `panelShift` | Optional: `"original"` leaves photo colour untouched; `"early"` fades patterned clothing sooner behind the headline; `[34, 10]` moves the person right and down in `panel` when a y or g tail comes close |
| `partner` | Optional: "Jointly with ..." |

2. Run `python3 church-templates/flyer.py church-templates/briefs/private-<yyyy-mm-dd>.json`
3. Read the report, then look at the **preview image only**. Fix the brief and rerun if something is wrong.
4. Send the user the `-feed.jpg` and `-status.jpg` files with a two-line message.

## Rules
- Ask in one message for anything missing: topic, date, time, venue, speaker. Never invent them. If only the scripture wording is missing, quote the KJV exactly and ask them to confirm it.
- Title, tab and second line must read naturally in order: "Begin / with the / Word".
- Check the photo for jewellery and offer to remove it. Never lighten skin or alter a face.
- `private-` files stay out of Git: the repository is public. Nothing needs committing for a normal flyer.
- For a new kind of design, use the `design-studio` skill instead.
