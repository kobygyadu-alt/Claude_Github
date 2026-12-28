---
name: legon-flyer
description: Make a finished Bible Study or Prayer Meeting flyer and WhatsApp status for Legon Seventh-day Adventist Church from a topic, date, venue and speaker, in the approved house style. Use for any weekly Bible study, prayer meeting, guest speaker or panel flyer, or to change the date, speaker, photo, colour or wording of one.
---

# Legon flyer

One command makes everything. The design is already approved, so do not redesign, critique or read the source files.

1. Write `church-templates/briefs/private-<yyyy-mm-dd>.json` (copy the shape of `briefs/example.json`):

| Field | Notes |
|---|---|
| `event` | `study` (default), `prayer` (Prayer Meeting mark, Olive & honey colours) or `service` (Prayer Service mark) |
| `headline` | 1 to 3 lines holding only the big words: `["Begin", "Word"]` |
| `title` | Optional: the full topic for the file name, when the headline leaves out a word such as "The" |
| `tab` | The small linking words, read between the last two lines: `"with the"`. `""` for none |
| `scripture`, `verse`, `study` | Reference; the verse with `\n` at natural pauses; the line under it, e.g. `"John 1:1 (KJV). We’ll study verses 1–14."` |
| `date` | `2027-01-03`. The weekday is worked out |
| `time`, `venue`, `venueNote` | Keep `venueNote` short |
| `link` | Makes the QR code. Omit if none |
| `speakers` | 0 to 3 of `{name, role, photo}`. Any photo works: the background is removed and faces are matched |
| `layout` | Leave out. The standard style picks the right layout for no speaker, one, two or three. Only if the user asks for the earlier style: `behind`, `tucked`, `byline` or `prints` |
| `palette` | Leave out for the weekly Bible Study. Otherwise by purpose: `olive` prayer and reflection, `clay` fellowship and outreach, `plum` special worship, `midnight` evening studies and slides, `original` the lighter blue version |
| `fonts` | Leave out for the standard (`manrope`). For special occasions: `canela`, `instrument`, `ivy` or `urbanist` |
| `topic` | How the topic is set. Leave out and the small word is tucked in neatly. For variety: `ribbon` (the word runs along a ribbon into the bookmark) or `stack` (three bold lines of one width). Needs two headline lines and a `tab` |
| `backdrop` | Optional picture, faded very lightly into the paper. Best with one clear subject, such as praying hands |
| `partner` | Optional: "Jointly with ..." |

2. Run `python3 church-templates/flyer.py church-templates/briefs/private-<yyyy-mm-dd>.json`
3. Read the report, then look at the **preview image only**. Fix the brief and rerun if something is wrong.
4. Send the user the two finished files from `output/finished/` with a two-line message.

## File names
Every finished flyer is named `<yyyy-mm-dd>_<Event>_<Topic>_<Feed or Status>.jpg`, for example `2027-01-03_Bible-Study_Begin-with-the-Word_Feed.jpg`. The command does this. Use the same format for anything made by hand; add `_Option-<Name>` at the end only when sending several choices. Never send files with working names such as `private-...`.

## Rules
- The layout never changes. The topic can be creative, but always one compact, clear block.
- Good topics split into two big words and a linking word: "Begin / with the / Word", "Pray / without / ceasing".
- Ask where a backdrop picture came from. Leave out any with jewellery showing.
- Ask in one message for anything missing: topic, date, time, venue, speaker. Never invent them. If only the scripture wording is missing, quote the KJV exactly and ask them to confirm it.
- Title, tab and second line must read naturally in order: "Begin / with the / Word".
- Check the photo for jewellery and offer to remove it. Never lighten skin or alter a face.
- `private-` files stay out of Git: the repository is public. Nothing needs committing for a normal flyer.
- For a new kind of design, use the `design-studio` skill instead.
