---
name: legon-flyer
description: Make a finished Bible Study or Prayer Meeting flyer and WhatsApp status for Legon Seventh-day Adventist Church from a topic, date, venue and speaker, in the approved house style. Use for any weekly Bible study, prayer meeting, guest speaker or panel flyer, or to change the date, speaker, photo, colour or wording of one.
---

# Legon flyer

One command makes everything. The design is already approved, so do not redesign, critique or read the source files.

The **standard** keeps the approved format: header with the event mark, topic, coloured panel for the verse or speaker, "When" and "Where" with icons, QR code and footer, all ending on one right edge. The topic is one compact group with open space all round it, and Urbanist is used throughout. Reviewers asked for negative space, not a new layout, so never fill the space around the topic or remove parts of the format. Keep the wording short.

1. Write `church-templates/briefs/private-<yyyy-mm-dd>.json` (copy the shape of `briefs/example.json`):

| Field | Notes |
|---|---|
| `event` | `study` (default), `prayer` (Prayer Meeting mark, Olive & honey colours) or `service` (Prayer Service mark) |
| `headline` | The topic in 1 to 3 short lines: `["Begin", "Word"]` with a `tab`, or the whole topic as it reads: `["The Fulfillment", "of Prophecy"]` with no `tab`. Use the second way when the small word would read out of order |
| `title` | The full topic for the file name, only if it differs from the headline |
| `subtitle` | Optional second half of the theme, set small under the topic: `"God Keeps His Promises"` |
| `tab` | The small linking words, read between the last two lines: `"with the"`. `""` for none |
| `scripture`, `verse`, `study` | Reference; the verse with `\n` at natural pauses; the line under it, e.g. `"John 1:1 (KJV). We’ll study verses 1–14."` |
| `date` | `2027-01-03`. The weekday is worked out |
| `time`, `venue`, `venueNote` | Keep `venueNote` short |
| `link` | Makes the QR code. Omit if none |
| `speakers` | 0 to 3 of `{name, role, photo}`. Any photo works: the background is removed and faces are matched |
| `layout` | Leave out for the standard, which handles no speaker, one, two or three. Only if the user asks: `edition` (the earlier, larger topic), `simple` (plain text, no panel or icons), `behind`, `tucked`, `byline` or `prints` |
| `palette` | Leave out for the weekly Bible Study. Otherwise by purpose: `olive` prayer and reflection, `clay` fellowship and outreach, `plum` special worship, `midnight` evening studies and slides, `original` the lighter blue version |
| `fonts` | Leave out for Urbanist throughout. For special occasions: `manrope`, `canela`, `instrument` or `ivy` |
| `topic` | Leave out. `ribbon` or `stack` gives the earlier, larger topic treatments |
| `backdrop` | Optional picture, faded very lightly into the paper. Best with one clear subject, such as praying hands |
| `accentWord` | Optional: a word from the topic that the verse repeats, shown in gold in the verse, e.g. `"Word"` in John 1:1. No-speaker flyers only; leave out unless the echo is real |
| `partner` | Optional: "Jointly with ..." |

2. Run `python3 church-templates/flyer.py church-templates/briefs/private-<yyyy-mm-dd>.json`
3. Read the report, then look at the **preview image only**. Fix the brief and rerun if something is wrong.
4. Send the user the two finished files from `output/finished/` with a two-line message. The join link is not printed on the flyer, so include a caption with the link in it.

## File names
Every finished flyer is named `<yyyy-mm-dd>_<Event>_<Topic>_<Feed or Status>.jpg`, for example `2027-01-03_Bible-Study_Begin-with-the-Word_Feed.jpg`. The command does this. Use the same format for anything made by hand; add `_Option-<Name>` at the end only when sending several choices. Never send files with working names such as `private-...`.

## Rules
- The layout never changes, and nothing is added to it.
- Good topics split into two big words and a linking word: "Begin / with the / Word", "Pray / without / ceasing".
- Ask where a backdrop picture came from. Leave out any with jewellery showing.
- Ask in one message for anything missing: topic, date, time, venue, speaker. Never invent them. If only the scripture wording is missing, quote the KJV exactly and ask them to confirm it.
- Title, tab and second line must read naturally in order: "Begin / with the / Word".
- Check the photo for jewellery and offer to remove it. Never lighten skin or alter a face.
- `private-` files stay out of Git: the repository is public. Nothing needs committing for a normal flyer.
- For a new kind of design, use the `design-studio` skill instead.
