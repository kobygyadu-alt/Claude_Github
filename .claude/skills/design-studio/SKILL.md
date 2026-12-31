---
name: design-studio
description: Design flyers, posters, social posts, quote cards and event graphics to a professional standard, for Legon Seventh-day Adventist Church or any other client. Use for any graphic design request, critique, redesign, or when asked to study design and learn from references.
---

# Design studio

A small design team with a written memory. The memory is what makes it improve: nothing is learned unless it is written into `references/`.

**For a normal weekly Bible Study flyer, stop here and use the `legon-flyer` skill.** This one is for new designs. **For a photographic poster built on one visual idea, or when AI-generated images are involved, use `concept-poster`.**

## Before designing, read
1. `references/principles.md`: the rules we work by
2. `references/reference-study.md`: what the client's favourite designs do, measured
3. `references/learning-log.md`: newest lessons, including our own mistakes
4. For the church: `references/legon-design-guide.md` first (the client's own guide, which overrules everything older), then `/DESIGN-BRIEF.md` and `church-templates/README.md`

## One church, one look (client's rule)
**Newer rule:** follow `references/legon-design-guide.md`: picture on top, service colour below, Fraunces topic, Outfit details. The rest of this section describes the earlier linen style.

Every Legon SDA flyer follows the Bible Study design in `church-templates/edition.mjs`: linen page, church logo top left, event mark top right, thin rule, large headline with the gold tab, stitched ribbon, panel, then date, time and venue. Between events, change only the palette, the event mark, the words and the backdrop picture. A picture goes **very faintly into the paper**, as texture (`fade.py`), with all the information laid over it.

**The topic is where we play.** The layout stays; the topic lettering can be different each time. It must always be one compact, clear block: tight letters, tight lines, no holes, and the small linking word used as part of the idea. Ready-made in `edition.mjs` as `lock`: `ribbon` (the word sits on a ribbon that runs into the bookmark), `stack` (three lines of one width), `pocket` (tucked in). Set `track` to about -0.05.

## The process
| Step | Who (`.claude/agents/`) | Leaves behind |
|---|---|---|
| 1. Study | `design-scout` | Findings with sources, added to the log |
| 2. Idea | `art-director` | One sentence: "This is the one where ..." |
| 3. Make | `flyer-designer` | A rendered design, tested with long text and at thumbnail size |
| 4. Judge | `design-critic` | A score out of 10 and the three most valuable fixes |
| 5. Learn | whoever ran the job | One or two lines in the log |

Work through the steps yourself for small jobs. Use separate agents when the user asks for them, or for a critique, where fresh eyes matter most.

## Never
- For the church, use a colour outside `references/legon-design-guide.md` without asking the client.
- Start from decoration. Start from the message.
- Copy a reference. Take the principle, never the artwork, layout or lettering.
- Alter the official logo, or run anything behind or over its clear space.
- Publish a photo without knowing where it came from, or change how a real person looks. For this church, check people for jewellery and offer to remove it.
- Invent dates, names, quotes or scripture. Check verses against the source.
- Commit private details, meeting links, people's photos or licensed stock files to this public repository.
- Give yourself a 10. Real viewers decide that.
