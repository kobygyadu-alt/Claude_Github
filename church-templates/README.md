# Church design templates

## Weekly Bible Study or Prayer Meeting flyer: one command
Fill in a copy of `briefs/example.json`, then run `python3 flyer.py briefs/private-<date>.json`. It sets the headline, places the gold tab, cuts out and matches the photos, makes the QR code, checks it scans, and writes the feed post, WhatsApp status and a small preview to `output/`. Needs Python 3 and Node with Playwright; other Python packages install themselves.

## Current system: the seventh column (`seventh.mjs`)
Built on the Adventist Creation Grid: words in six columns, the seventh kept for Sabbath and never given text.

| Template | Idea | Edit |
|---|---|---|
| `seven-study`, `status-seven-study` | A page of Scripture with its marker ribbon; details set as verses | `lines` (headline, one entry per line) |
| `seven-sabbath` | Six working days, then an open column of light | `lines`, speaker, photo |
| `seven-emmanuel` | Emmanu ("with us") + el ("God"), the l a lit candle | Details only: the artwork belongs to this theme |
| `seven-still` | Waves that settle in the seventh column | `lines`, `quote`, `speaker` |

Each headline line is set to the same width automatically. Two to four lines work best. The thinking behind it is in `.claude/skills/design-studio/`.

### The lit page (best quality)
`seven-study` can be printed on a realistic page: Bible paper, pressed ink and a woven ribbon, lit and rendered by `page-scene.py` (`pip install bpy`).
1. Make two layers: content files with `"template": "layer-ink"` (your `lines`) and `"layer-text"` (a `passage`; it is hidden unless you raise the `txt` value in `page-scene.py`), then build them.
2. `python page-scene.py output/<ink>.jpg output/<text>.jpg page.png 2160 2700 26` (several minutes; use `810 1012 10` for a quick look). Save it as `assets/private-page.jpg`.
3. Add `"opening"` (a short line of scripture) and `"scene": "assets/private-page.jpg"` to the `seven-study` content file and build it.

**Locked headline.** For a title with small linking words ("Begin with the Word"), put only the big words in `lines` and the small ones in `mid`, in both the ink layer and the page file. The big words close up and `mid` sits in the pocket beside the g's tail. `midStyle` is `tab` (needs `tab`, a cloth image) or `italic`; `study` is the line under the verse. The pocket position is tuned to "Begin / Word": check it for any other title.

**With a speaker.** `"template": "speaker-page"` with `"layout"`: `tucked` (printed photo under the ribbon, the default), `behind` (speaker rising behind the headline), `panel` (denim panel) or `byline` (small round portrait, best for weak photos). It needs `scene`, `tab`, `ribbon` (the ribbon cut out of the page), `photo` (a cut-out) and, if wanted, `credit`; `behind` also needs a blank page as `scene` and `letters`, the headline as its own layer. The WhatsApp version is `status-speaker-page`, which always uses the blank page and `letters`. Photo positions are set for one portrait: check them for each new speaker.

**Two or three speakers.** `"template": "panel-page"` (or `status-panel-page`) with `"layout"`: `prints` (photos laid on the page, the last under the ribbon) or `cards` (colour blocks, faces in matching tones, best for mixed photos). `speakers` is a list of `name`, `role`, `photo` and `head`: the centre, top and height of the head as fractions of the photo, plus the photo's height divided by its width. `head` keeps every face the same size. `partner` adds "Jointly with ..." beside the logo.

**Page washes.** The church's choice for Bible Study is `waves`. Add `"wash": "light"` (falling streaks) or `"wash": "waves"` (rippling bands) to any lit-page design, with the blank page as `scene`, plus `letters` and `ribbon`. `washStrength` (default 0.25, kept soft on purpose) sets how strong it is. Small text darkens automatically. The textures are our own, drawn by `wash.py`.

**The Edition** (client revision, December 2026). `node edition.mjs content/<name>.json [set ...]` makes the linen page with a spine fold, stitched ribbon, navy headline and speaker panel, in feed and status sizes. Font sets: `manrope`, `urbanist`, `instrument`, `ivy`, `canela`, `lemon`; the last three use free stand-ins for paid fonts. Artwork is drawn by `edition-art.py`. For another event, set `event` (`prayer` or `service`), `palette`, and `backdrop`, a picture faded into the paper by `fade.py`. `flyer.py` uses this layout with `manrope` as the standard; `"palette"` (`original`, `olive`, `clay`, `plum`, `midnight`) uses the church's colour guide, `"fonts"` in the brief picks another set, and `"layout"` of `behind`, `tucked`, `byline` or `prints` gives the earlier style.

For WhatsApp status use the `status-` templates and `1620 2880`.

## The details section (`info.mjs`)
Every current design shares it: date, time and venue in labelled columns, the QR code beside the venue, then social handles and the link on their own line. Fields: `day`, `date`, `time`, `timeNote`, `venue`, `venueNote`, `qr`, `link`, `social`. The Seventh Column uses hairlines, The Pen uses capsule labels, Small World uses a floating card. Wording shrinks to fit; keep venue notes under about 30 characters.

## Alternative systems
| System | Templates | Idea |
|---|---|---|
| **The Pen** (`pen.mjs`) | `pen-study`, `pen-emmanuel`, `pen-sabbath`, `pen-still` | Bold type and real people, with one handwritten mark that makes the point |
| **Small World** (`world.mjs`) | `world-study`, `world-emmanuel`, `world-sabbath`, `world-still` | Miniature 3D scenes (`mini-scenes.py`) with tiny figures and lots of space |

`pen-study` and `pen-emmanuel` need the licensed photos in `assets/stock/`.

## Earlier sets

Eight ready-to-fill designs for Legon Seventh-day Adventist Church, 1080 × 1350 (exported at double size, 2160 × 2700).

| | With speaker photo | Name only |
|---|---|---|
| Sabbath Service | `sabbath-speaker` | `sabbath-name` |
| Bible Study | `bible-study-speaker` | `bible-study-name` |
| Prayer Meeting | `prayer-speaker` | `prayer-name` |
| Sermon Quote | `quote-speaker` | `quote-name` |

### Denim set
`denim-bible-study` and `denim-prayer` use only the church's denim blue (`#2F557F`), white and black, with Oswald and Noto Sans from the Adventist brand guidelines.

Bible Study also comes in three layouts with a speaker photo:
- `denim-bible-study-speaker-a`: speaker in front of the headline, with an open Bible behind
- `denim-bible-study-speaker-b`: hands and Bible, with the speaker in a frame
- `denim-bible-study-speaker-c`: an open Bible, one page white and one denim

Their stock photos are licensed from Adobe Stock (free collection: 627739903 and 295013385). Licensed photos can't be shared as loose files, so `assets/stock/` stays out of Git. Without that folder these two designs build with a missing-image warning; the finished images are in `output/`.

### Bible Study, second edition
Custom lettering, a larger topic with a hook question, and bigger details.
- `study-topic`: the topic is the headline, with light rising from an open Bible
- `study`: hands and Bible, no speaker
- `study-a`, `study-b`, `study-c`: with a speaker photo

**House style: denim.** Bible Study uses `study-topic` and `status-study-denim`. Prayer Meeting uses `prayer-theme`, `prayer-theme-speaker` and `status-prayer-theme`.

Further prayer looks: `prayer-panel` (angled panel with a speaker), `prayer-surrender`, `prayer-quiet` and `prayer-cross`. The first three use supplied photos kept in `assets/stock/`; **confirm the rights before publishing**. Their images stay out of Git.

**Also available:** `study-dawn` and its status version `status-study-dawn`, for special seasons.

Alternative looks, each with its own colour and typeface:
- `study-dawn`: dawn light, Instrument Serif
- `study-marked`: gold, with the verse highlighted, Bricolage Grotesque
- `study-spark`: orange, hands and Bible, Archivo Expanded
- `study-woven`: burgundy with a woven strip, Fraunces

`study-topic-x` is the topic-led design with its own `pal` (deep, bg, glow) and `face` (CSS) settings, for comparing colours and fonts.

The lettering is drawn by `lettering.py`. For online meetings, make a QR code with `pip install segno`, then `segno "https://your-link" -o photos/qr.svg --border 1 --scale 10`, and set `"qr": "photos/qr.svg"`. Name these files `private-...` so meeting links stay out of this public repository.

### Prayer extras
In a prayer content file, `"event": "service"` changes the lettering to PRAYER SERVICE, `"subtitle"` adds a line under the theme, and `"social": "@yourhandle"` adds the Facebook, Instagram and TikTok row. `status-prayer-surrender` is the status size of `prayer-surrender`.

### Colours
Add `"colour": "amethyst"`, `"nile"` or `"miracle"` to a denim design's content file to recolour it. Gold, white and the logo do not change.

## Make a new design
1. Copy a file in `content/`, for example `sabbath-speaker.json` to `2027-01-02.json`, and change the words.
2. For a speaker photo, run `python cutout.py photo.jpg`, then set `"photo": "photos/photo.png"`.
   If the person sits too far to one side or too small, adjust `"photoX"`, `"photoY"` (pixels) and `"photoZoom"` (1 = normal, 1.2 = larger).
3. Run `node build.mjs 2027-01-02`. The finished image appears in `output/`.

In a sermon quote, put *stars* around the key words to pick them out in colour.

Wording shrinks to fit its space. If something is still too long, the build prints a warning.

Add `"photoTone": "natural"` to keep a photo in full colour (otherwise it is tinted to match), and `"credit": "Photo: Name"` to credit a photographer.

The official logo is built in. Its usage rules are in `assets/logo/README.txt`.

Speaker photos in `photos/`, and files whose names start with `private-`, stay out of Git because this repository is public.

## Needs
Node.js with Playwright (`npm i -g playwright`), and Python with `rembg[cpu]` for photo cut-outs.

## Credits
- Fonts: Anton, Big Shoulders, Protest Revolution, Onest, Instrument Serif, Oswald, Noto Sans, EB Garamond, Ms Madi, Fraunces, Archivo, Bricolage Grotesque, Bodoni Moda, Alfa Slab One (Google Fonts, SIL Open Font License)
- Bibles, window light, paper and grain: made for this project. The open Bible shows John 1–2 (KJV).
- `praying-woman.png`: cut from a supplied photo. **Confirm its licence before publishing.**

## Countdown flyer
`node countdown.mjs briefs/private-countdown.json` makes a feed image and a WhatsApp status. The brief needs `badge` (3 lines), `date`, `postDate`, `theme`, `time`, `venue` (2 lines), `phone` and `photo` (a background-free PNG of the group). To make the next day's flyer, change only `postDate`. Font: Sofia Sans Extra Condensed (OFL).

**Green version:** `countdown.html` (1080x1350, Olive & honey) reads the same brief. Render and check it with `node render-countdown.mjs`. Optional brief fields: `website`, `whatsapp`. It needs that small server to load the brief, so double-clicking the HTML file shows no text.

**Bright version:** `countdown-bright.html`, from the same brief: `node render-countdown.mjs bright`. Its brighter greens were requested by the client for this event and are not in the church colour guide.

**Other colours, same bright layout:** `node render-countdown.mjs blue` (or `clay`, `plum`, `midnight`). These use the church colour guide.

**WhatsApp status (1080x1920):** add `status`, e.g. `node render-countdown.mjs plum status`. Works with `bright`, `blue`, `clay`, `plum` and `midnight`.

**More colours:** `coral`, `moss`, `ice` and `orange` come from palettes the client sent; they are not in the church colour guide. **Another day:** add `post=`, e.g. `node render-countdown.mjs moss status post=2026-12-30`; the number and "Day/Days to go" update themselves.

**The stone of help:** `countdown-stone.html`, for the day before an event whose theme is Ebenezer (1 Samuel 7:12). The "1" is a carved stone made by `stone.py`. Render: `node render-countdown.mjs stone post=2026-12-30` (add `status` for WhatsApp). The brief also takes `verse` and `verseRef`.
On the day itself, `post=` the event date gives a plain stone at sunrise with "Today" and the time (`python3 stone.py EBENEZER plain` makes that stone).

## Back to the Altar (31st Night)
`back-to-the-altar.html`: twelve stones for twelve months, with the fire of 1 Kings 18 above December. First run `python3 altar.py stones.png candle.jpg` (12 cut-out stones; a flame on black), then `node render-countdown.mjs altar` (add `status` for WhatsApp). Wording: `briefs/private-altar.json` with `title`, `sub`, `event`, `date`, `time`, `venue`, `verse`, `verseRef`, `social`.

**Reminder flyer:** `altar-hands.html`, "What will you bring to the altar?" First run `python3 hands.py hands.jpg 2026` to carve the year, then `node render-countdown.mjs altar-hands` (add `status`). It uses the same brief, plus `ask` for the question. `hands.py` is set to the stone's position in this one photo.

**The clock of stones:** `altar-clock.html`, the stronger reminder flyer. Eleven stones with words and a blank one placed at twelve. Make the picture for each size with `python3 clock.py stones.jpg stones-cutout.png hands.jpg feed "joy,grief,..."` (11 words, from one o'clock; then again with `status`), then `node render-countdown.mjs altar-clock [status]`. The brief needs `askRound`, the question in four short lines. The cut-out guide in `clock.py` is set to this one hands photo.
**Night sky version (preferred):** add `--night` to the `clock.py` command, then `node render-countdown.mjs altar-night [status]`. Star trails turn round the centre of the clock and become gold at twelve.
**Real surfaces:** add `--ground=photo.jpg --name=slate` to `clock.py` (names: `slate`, `sand`, `paper`, `kraft`, `concrete`), then `node render-countdown.mjs altar-slate [status]`. `--ring=chalk` or `--ring=finger` draws the rim of the clock. The hand cut-out is saved to `assets/private-hands-matte.png`; delete it if the hands photo changes.
**Final slate version, "Tomorrow" or "Tonight":** make the picture with `clock.py ... --ground=slate.jpg --name=slate-light --ring=chalk --light=1 --tight=1`, then `node render-countdown.mjs altar-tomorrow [status] post=2026-12-30`. The question is drawn in chalk that follows the slate's grain. Posting on the day itself says "Tonight".
**The same on sand or concrete:** make the pictures with `--name=sand-light --ring=finger --light=.42` or `--name=concrete-light --ring=charcoal --light=.5 --lift=1.2` (both with `--tight=1`), then render `altar-tomorrow-sand` or `altar-tomorrow-concrete`. The question is pressed into the sand, or drawn in charcoal on the concrete.

**Final files:** add `hd` to any render command for a 3240 px wide image, e.g. `node render-countdown.mjs altar hd`.

**Tonight (the end of the story):** make the picture with `clock.py ... "<11 words>,me" --ground=slate.jpg --name=tonight --ring=chalk --final=1` for `feed` and `status`, then `node render-countdown.mjs altar-tonight [status] [hd]`. The twelfth stone is in place and says "me" (Romans 12:1), with the flame in the middle.

## The table: the year-round template
One wooden table, always a place for you. Each service lays something different on it, a handwritten card marks the empty place, and the table melts into one deep colour that carries all the information.

1. Copy `briefs/table-example.json` to `briefs/private-week.json` and fill in the week. Services: `prayer`, `worship`, `study`, `communion`, `washing`. Leave out any not needed. Optional: `sub`, `note`, `verse`, `verseRef`; `"online": true` adds GMT to the time.
2. `node table.mjs briefs/private-week.json [service] [hd]` makes a feed post and WhatsApp status for each service, plus a "This week" summary of them all.

The weekday comes from the date, the headline finds its own size and line breaks, and the script reports missing words, overlaps and text near an edge. The photos are private: `assets/private-table-<service>.jpg`, `private-table-empty.jpg` and `private-paper.jpg`. After changing the empty table, run `python3 table-light.py`. After changing the communion or washing photo, run `python3 table-move.py`, which brings the cup and towel up into view.

**With a speaker's picture:** the portrait becomes a printed photo lying on the table. Run `python3 speaker.py photo.jpg simeon` (it removes the background, finds the face and sizes every head alike; skin and features are never changed). Then in the week file use `"speakers": [{ "name": "...", "role": "...", "photo": "simeon" }]`, one or two people, in place of `speaker`. `"photo": "sample"` shows a stand-in. Communion always shows the name only. `tag=name` in the command saves a separate copy. `python3 table-speaker.py` rebuilds the cleared tables if the table photos change.

**Changing pictures, constant lower half:** add `"picture"` to a service to replace the table with a scene: `candle`, `sunset`, `bible`, `kneel`, `seedling`, `tablets`, `supper`, `cup` (Communion without the loaf), `window` (kneeling in prayer), `group` (Bible study), `hands`, `redcup`, `dove` (cropped below the stained glass) (list in `PICS` in `table.html`; files `assets/private-pic-<name>.jpg`). With a picture and one speaker, the speaker stands in front as a cut-out; `"side": "left"` or `"right"` overrides the position. Without a picture, the table and printed photo are used. `"speakerStyle": "arch"` puts one speaker in a church window and `"paper"` makes a paper cut-out with the name on a gold strip; both work with or without a picture. `"hero"` has no frame: the scene turns into one tone of the service colour, with a large speaker in natural colour and the name in the details under a "Speaker" label (add `"side": "right"`). `"small"` is for weak photos: a round portrait and name under the theme, for one or two speakers, with the scene as the main picture. `speaker.py` measures the head and says which style the photo can carry. The "This week" flyer is white with one solid block per service. Colours never change: prayer green, Sabbath blue, Bible study purple, communion wine, foot washing turquoise. Give the venue without the church's name ("At church, Legon"), because the logo already says it.

## Design guide and Photoshop files
- **Guide:** `node brand-guide.mjs` prints `brand-guide.html` to `output/private-brand-guide.pdf`. It uses small copies of the finished flyers in `output/private-guide/`.
- **Photoshop:** `node psd.mjs briefs/private-week.json prayer feed out/Name.psd` (or `status`) rebuilds a flyer as a layered 2160 px file: live text, solid colour layers with masks, separate pictures and logo. First run `npm i ag-psd pngjs` in any folder and set `PSD_MODULES` to its `node_modules`. It supports flyers with no speaker photo and the `hero` and `small` speaker styles. The paper grain is left out.
- **Fonts for Photoshop:** `python3 kit-fonts.py out-folder` makes installable copies. Install them before opening the files.

## Special events on the service layout
`tendays` (green) and `tendaysviolet` are extra services in `table.html` for 10 Days of Prayer. In any service, `dayText`, `big` and `bigSmall` replace the weekday and time with a date range ("6–16", "January"). Add `a4` for a poster, e.g. `node table.mjs briefs/private-tendays.json tendays a4 hd`; `psd.mjs` accepts `a4` too.

**10 Days of Prayer set:** `ten-days-art.py d1 ... d11 c5 ... c1` makes the pictures (each day something rises from the open Bible and one more star is lit; the countdown shows it closed). It uses private cut-outs and fixed scratch paths, so change those at the top first. Flyers: `node table.mjs briefs/private-ten-all.json day1 count5 celebration`. Quote and prayer point cards: `node ten-cards.mjs [hd] [day ...]`, wording in `briefs/private-ten-cards.json`.
`ten-prayer-card.html` prints four name cards on one A4 sheet. In a brief, `lines`, `statusLines` and `cap` hold titles to the same height across a series.

## Happy New Year (open door)
`python3 new-year.py photo.jpg 2027 Outfit-Bold.ttf` relights a photo of the aisle and open doors, and lays the year on the floor as sunlight; then `node new-year.mjs [hd]`. Measurements in the script fit one photo. The client set this design aside as not thankful or uplifting enough.

## Happy New Year (thanksgiving)
`python3 new-year-thanks.py church.jpg people.jpg cutouts-folder font.ttf [wreath-4x.png]` makes two bright pictures that melt into white: `crown` (the harvest wreath is the zero of 2027, Psalm 65:11) and `praise` (handkerchiefs and doves, Psalm 100:4). Then `node new-year-thanks.mjs [hd]`. Measurements fit the two supplied pictures. Add `--only=crown` to redo just the empty church.

## Happy New Year (365 mornings)
One small sunrise for every morning of the year that is ending: twelve arcs (January outside), Sabbaths in gold. `python3 new-year-mornings.py sunrise.jpg [cutouts-folder]`, then `node new-year-mornings.mjs [hd]`. For another year change `YEAR` in `new-year-mornings.html`; leap years and Sabbaths work themselves out (also change the words). Video: `node new-year-mornings.mjs frames <folder> 0 361`, then join with ffmpeg at 30 frames a second and hold the last frame.
**Church name placement (thanksgiving design):** `node new-year-thanks.mjs only=crown brand=sign hd` with `sign` (centred signature, recommended), `top` (nameboard) or `band` (navy foot). Leave `brand` out for the old corner logo.

**Time range and speaker on the 10 Days flyers:** in the brief use `"hours": "6:30–8:00", "hoursSmall": "pm"`, `venue` and `speaker`. To show the speaker beside the picture, add `"speakers": [{"name": "…", "photo": "name"}], "speakerStyle": "beside"` after preparing the photo with `speaker.py`.

**10 Days invitation and video:** `node table.mjs briefs/private-ten-all.json invite` and `node ten-video.mjs briefs/private-ten-all.json output/private-tv 3`, then join `output/private-tv/f/%04d.jpg` with ffmpeg at 30 frames a second. `"instead"` in a service adds a line under the speaker, such as "In place of Prayer Meeting".

**10 Days auditorium slides:** `node ten-slides.mjs <folder> [day…]`, then `python3 ten-slides-pptx.py <folder> output/private-ten-slides`. One PowerPoint per night (0 is the announcement, 11 the Sabbath Celebration). Slides are pictures, with the words in the notes.

## Year theme backdrop (19 x 10 feet)
`python3 backdrop.py <photo folder> <cutouts folder> stones|path|kneel [pixels per foot]` makes the picture, then `node backdrop.mjs [pixels per foot] [design…]` adds the words. 200 pixels a foot is for approval; render larger for print. Measurements fit the 2027 pictures.

**Message-first backdrops (client's preference):** `backdrop-tone.py <photos> <cutouts> ember|dawn|emerald [pixels per foot]`, then `node backdrop.mjs [pixels per foot] ember dawn emerald`.

**Idea-led backdrops:** `backdrop-idea.py <photos> <cutouts> people|roots [pixels per foot]`, then `node backdrop.mjs [pixels per foot] people roots`. Needs `Outfit-Black.ttf` (weight 900) in the cut-outs folder.

**More idea-led backdrops:** `backdrop-more.py <photos> <cutouts> gap|inside|twelve [pixels per foot] [stones laid, 1 to 12]`, then `node backdrop.mjs [pixels per foot] gap inside twelve twelve-3`.

**Scripture-led lettering:** `backdrop-word.py <photos> <cutouts> repaired|place [pixels per foot]`, then `node backdrop.mjs [pixels per foot] repaired never place`. `place` uses an alphabet drawn in the script (`glyph`); `never` builds its flame from `briefs/altar-verses.json`. Needs `Cinzel-900.ttf` in the cut-outs folder. Fonts in `fonts/backdrop` are open licence.

**Quiet backdrops (the standard for this theme):** `backdrop-quiet.py <photos> <cutouts> hands|hands-light|knees [pixels per foot]`, then `node backdrop.mjs [pixels per foot] hands hands-light knees`. One photograph, one colour, one serif. No effects.

**Backdrops from the 31st Night designs (client's chosen direction):** `backdrop-stones.py <photos> <cutouts> fire|circle|morning|slate|city [pixels per foot]`, then `node backdrop.mjs [pixels per foot] <design…>`. `slate` and `city` are the developed versions of `fire` and `morning`, with real backgrounds.

**Finished year backdrops:** `backdrop-final.py <photos> <cutouts> legon|through [pixels per foot]`, then `node backdrop.mjs [pixels per foot] legon through`. Cut-outs needed: `family.png`, `altar12.png`.
**Fused year backdrop (single ink):** `backdrop-fused.py <photos> <cutouts> fused|fused-earth [pixels per foot]`, then `node backdrop.mjs [pixels per foot] fused fused-earth`.
**Poster backdrops (from the client's references):** `backdrop-poster.py <photos> <cutouts> story|aisle [pixels per foot]`, then `node backdrop.mjs [pixels per foot] story aisle`. The title is drawn as outlines from Anton, so it can be bent or stacked.
