// Headless capture of the live Onyx gnoweb pages + hosted player for the demo video.
// Usage: node scripts/capture.js   (from video/; needs puppeteer-core + google-chrome)
const puppeteer = require("puppeteer-core");
const fs = require("fs");
const NS = "g1jkf2y770ekgzpy6g54n6er33u2j4d7q5xa8wa8";
const WEB = "https://onyx.testnets.gno.land";
const R = `${WEB}/r/${NS}/lutebox`;
const P = `${WEB}/p/${NS}/chiptune`;
const PLAYER = "https://akagami297.github.io/lutebox/";
const TIP = process.env.TIP_TX || "EAC1ACBC136576875DEF3C690019ECACA85EC0CD2331A9D759CBF8153F6FAB15";
const PAGES = {
  home: R, song6: `${R}:song/6`, song7: `${R}:song/7`, tree7: `${R}:song/7/tree`,
  abc6: `${R}:song/6/abc`, guide: `${R}:guide`, help: `${R}$help&func=Compose`,
  pkg: `${P}$source&file=chiptune.gno`, gnoscan: `https://gnoscan.io/transactions/details?txhash=${TIP}&chainId=onyx-1`,
};
const only = process.argv.slice(2);
(async () => {
  const b = await puppeteer.launch({ executablePath: "/usr/bin/google-chrome", headless: true,
    args: ["--no-sandbox", "--hide-scrollbars", "--force-color-profile=srgb"] });
  const pg = await b.newPage();
  await pg.setViewport({ width: 1440, height: 810, deviceScaleFactor: 4 / 3 });
  for (const [name, url] of Object.entries(PAGES)) {
    if (only.length && !only.includes(name)) continue;
    await pg.goto(url, { waitUntil: "networkidle2", timeout: 90000 });
    await new Promise(r => setTimeout(r, name === "gnoscan" ? 8000 : 1500));
    await pg.screenshot({ path: `shots/${name}.png`, fullPage: true });
    // record heading/table/form positions (in screenshot pixels) to aim the scroll camera
    const marks = await pg.evaluate(() => [...document.querySelectorAll("h1,h2,h3,table,form,gno-form,svg,img,pre")].map(e => {
      const r = e.getBoundingClientRect(); return { tag: e.tagName, text: (e.textContent || e.getAttribute("alt") || "").trim().slice(0, 40),
        x: r.left + scrollX, y: r.top + scrollY, w: r.width, h: r.height }; }));
    fs.writeFileSync(`shots/${name}.marks.json`, JSON.stringify(marks.map(m => Object.fromEntries(Object.entries(m).map(([k, v]) => [k, typeof v === "number" ? Math.round(v * 4 / 3) : v]))), null, 1));
    console.log("shot", name);
    if (name === "gnoscan") { // open the Events tab to show the royalty transfers
      await pg.evaluate(() => { const e = [...document.querySelectorAll("*")].find(x => x.children.length === 0 && x.textContent.trim() === "Events"); (e.closest("button") || e).click(); });
      await new Promise(r => setTimeout(r, 3000));
      await pg.screenshot({ path: `shots/gnoscan-events.png`, fullPage: true });
      console.log("shot gnoscan-events");
    }
  }
  // Player: one frame per playhead step, drawn by the player's own draw().
  for (const id of [7, 6]) {
    if (only.length && !only.includes("player" + id)) continue;
    await pg.goto(`${PLAYER}?id=${id}`, { waitUntil: "networkidle2", timeout: 90000 });
    await pg.waitForFunction(() => document.querySelectorAll("#list tr").length >= 5, { timeout: 60000 });
    await new Promise(r => setTimeout(r, 1000));
    const song = await pg.evaluate(() => current);
    fs.writeFileSync(`player/song${id}.json`, JSON.stringify(song));
    await pg.screenshot({ path: `player/p${id}-idle.png` });
    await pg.evaluate(() => { document.getElementById("play").textContent = "■ Stop"; });
    for (let s = 0; s < song.steps; s++) {
      await pg.evaluate((s) => draw(current, s), s);
      await pg.screenshot({ path: `player/p${id}-${String(s).padStart(2, "0")}.png` });
    }
    console.log("player", id);
  }
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
