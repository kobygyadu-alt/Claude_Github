// Build the editable PowerPoint templates into design-system/templates/.
// Usage: node build_templates.js KENTE_PNG APPLY_THEME_JS
// Needs: pptxgenjs, sharp, and the Legon logo files from build_logo.py.
const path = require("path"), pptx = require("pptxgenjs"), sharp = require("sharp");
const { applyTheme } = require(path.resolve(process.argv[3]));
const D = path.join(__dirname, ".."), KENTE = path.resolve(process.argv[2]);
const LOGO = c => path.join(D, `logos/legon/primary/legon-sda-primary--${c}.png`);
const color = require(path.join(D, "tokens.json")).color, hex = n => color[n].$value.slice(1);
const THEME = { name: "Legon Adventist", headFontFace: "Noto Sans", bodyFontFace: "Noto Sans", colors: {
  dk1: hex("ink"), lt1: "FFFFFF", dk2: hex("denim"), lt2: "E8EEF1", accent1: hex("denim"), accent2: hex("campfire"),
  accent3: hex("ming"), accent4: hex("forest"), accent5: hex("grapevine"), accent6: hex("earth"), hlink: hex("denim"), folHlink: hex("grapevine") } };
const RATIO = 253.5 / 778.6, CLEAR = 60.03 / 778.6;   // logo file shape, and its built-in clear space

async function deck(file, title, W, H, make) {
  const p = new pptx(); p.defineLayout({ name: "PAGE", width: W, height: H }); p.layout = "PAGE";
  p.title = title; p.author = "Legon Seventh-day Adventist Church"; p.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  const C = p.SchemeColor, col = W / 7, six = W - col;
  const strip = await sharp(KENTE).extract({ left: 0, top: 0, width: 480, height: Math.round(480 * H / col) }).png().toBuffer();
  const ctx = { p, C, W, H, col, six, sect: title,
    rect: (x, y, w, h, c) => ({ rect: { x, y, w, h, fill: { color: c }, line: { color: c, width: 0 } } }),
    column: c => c === "kente" ? { image: { data: "image/png;base64," + strip.toString("base64"), x: six, y: 0, w: col, h: H } } : ctx.rect(six, 0, col, H, c),
    // m = left margin that the artwork, not the file edge, lines up with
    logo: (c, w, m) => ({ image: { path: LOGO(c), x: m - w * CLEAR, y: H - m - w * RATIO + w * CLEAR, w, h: w * RATIO, altText: "Legon Seventh-day Adventist Church" } }),
    ph: (name, type, x, y, w, h, size, c, o = {}) => ({ placeholder: { options: { name, type, x, y, w, h, fontSize: size, color: c, margin: 0, align: "left", valign: "top", ...o }, text: "" } }),
    add: (name, bg, objects, fill, notes) => {
      p.defineSlideMaster({ title: name, background: { color: bg }, objects });
      const s = p.addSlide({ masterName: name, sectionTitle: title });
      for (const [k, v] of Object.entries(fill)) s.addText(v, { placeholder: k });
      s.addNotes(notes); return s;
    } };
  p.addSection({ title }); make(ctx);
  const out = path.join(D, "templates", file); await p.writeFile({ fileName: out }); await applyTheme(out, THEME);
}
const photoNote = "Delete the grey box, then use Insert > Picture. Crop the picture to the same space and choose Send to Back. Use photos of our own members, with their consent.";
const photo = (x, s, w, h) => s.addText("Your photo here", { isTextBox: true, objectName: "Photo area", x: 0, y: 0, w, h, align: "center", valign: "middle", fontSize: 20, color: x.C.text2, fill: { color: x.C.background2 } });

(async () => {
  await deck("legon-whatsapp-posts.pptx", "WhatsApp posts", 10, 10, x => {
    const { C, ph, six } = x, m = .75, w = six - 2 * m, L = 4.9;
    x.add("Welcome", C.accent1, [x.column("kente"), x.logo("white", L, m),
      ph("title", "title", m, .8, w, 3.9, 72, C.background1, { bold: true, lineSpacingMultiple: .92 }), ph("body", "body", m, 5.0, w, 1.8, 34, C.background1)],
      { title: "Akwaaba.\nWorship\nwith us.", body: "Every Sabbath (Saturday)\n9:00 am, Legon, Accra" },
      "Confirm the time and place before the first use. To share: File > Export > PNG.");
    x.add("Event", C.background1, [x.column(C.accent5), x.logo("denim", L, m),
      ph("title", "title", m, .8, w, 3.0, 56, C.accent5, { bold: true, lineSpacingMultiple: .95 }), ph("body", "body", m, 4.0, w, 3.0, 34, C.text1, { lineSpacingMultiple: 1.1 })],
      { title: "Event name goes here", body: "Day and date\nStart time\nVenue\nWho to call" }, "Keep the event name to six words or fewer.");
    photo(x, x.add("Event with photo", C.accent1, [x.column(C.accent2), x.logo("white", L, m),
      ph("title", "title", m, 4.0, w, 1.8, 44, C.background1, { bold: true, valign: "bottom", lineSpacingMultiple: .95 }), ph("body", "body", m, 6.05, w, 1.25, 30, C.background1)],
      { title: "Event name", body: "Day, date and start time\nVenue" }, photoNote), six, 3.7);
    x.add("Scripture", C.accent3, [x.column(C.accent1), x.logo("white", L, m),
      ph("title", "title", m, .8, w, 4.7, 54, C.background1, { fontFace: "Noto Serif", bold: false, lineSpacingMultiple: 1.05 }), ph("body", "body", m, 5.7, w, .8, 32, C.background1)],
      { title: "Remember the sabbath day, to keep it holy.", body: "Exodus 20:8, KJV" }, "Always name the Bible version.");
    x.add("Notice", C.accent2, [x.column(C.accent1), x.logo("white", L, m),
      ph("title", "title", m, .8, w, 3.0, 56, C.background1, { bold: true, lineSpacingMultiple: .95 }), ph("body", "body", m, 4.0, w, 3.0, 34, C.background1, { lineSpacingMultiple: 1.1 })],
      { title: "What has changed", body: "The new day, time or place.\nWhat to do next." }, "Use this orange design only for urgent changes, so people learn to notice it.");
  });
  await deck("legon-flyer-a5.pptx", "A5 flyers", 5.827, 8.268, x => {
    const { C, ph, six } = x, m = .5, w = six - 2 * m, L = 3.2;
    x.add("Flyer pattern", C.accent1, [x.column("kente"), x.logo("white", L, m),
      ph("title", "title", m, .55, w, 1.95, 40, C.background1, { bold: true, lineSpacingMultiple: .95 }), ph("intro", "body", m, 2.75, w, 1.3, 17, C.background1), ph("details", "body", m, 4.3, w, 2.1, 20, C.background1, { bold: true, lineSpacingMultiple: 1.15 })],
      { title: "Event name goes here", intro: "One or two sentences on what will happen and who should come.", details: "Day and date\nStart time\nVenue\nPhone number" }, "Print at 100% on A5, or two to a sheet on A4.");
    photo(x, x.add("Flyer photo", C.background1, [x.column(C.accent1), x.logo("denim", L, m),
      ph("title", "title", m, 3.6, w, 1.05, 30, C.text2, { bold: true, lineSpacingMultiple: .95 }), ph("intro", "body", m, 4.72, w, .7, 14, C.text1), ph("details", "body", m, 5.5, w, 1.1, 16, C.text1, { bold: true, lineSpacingMultiple: 1.1 })],
      { title: "Event name goes here", intro: "One sentence on what will happen and who should come.", details: "Day, date and start time\nVenue\nPhone number" }, photoNote), six, 3.3);
  });
})();
