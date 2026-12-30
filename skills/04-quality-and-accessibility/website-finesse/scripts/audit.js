// Website finesse audit. Run in the page (console or browser JavaScript tool).
// Read-only: changes nothing and sends nothing. Returns { page, fail, review, info }.
(() => {
  const out = { fail: [], review: [], info: [] };
  const add = (level, check, items) => {
    const list = [...new Set(items)];
    if (list.length) out[level].push({ check, count: list.length, examples: list.slice(0, 5) });
  };
  const $$ = (s, root = document) => [...root.querySelectorAll(s)];
  const css = (el) => getComputedStyle(el);
  const visible = (el) => {
    const r = el.getBoundingClientRect();
    return r.width > 1 && r.height > 1 &&
      (!el.checkVisibility || el.checkVisibility({ opacityProperty: true, visibilityProperty: true }));
  };
  const name = (el) => {
    const id = el.id ? `#${el.id}` : "";
    const cls = typeof el.className === "string" && el.className.trim() ? `.${el.className.trim().split(/\s+/)[0]}` : "";
    const text = (el.textContent || "").trim().replace(/\s+/g, " ").slice(0, 30);
    return `${el.tagName.toLowerCase()}${id}${cls}${text ? ` "${text}"` : ""}`;
  };
  const ownText = (el) => [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim());

  // Any CSS colour to [r, g, b, a], including oklch().
  const ctx = Object.assign(document.createElement("canvas"), { width: 1, height: 1 }).getContext("2d", { willReadFrequently: true });
  const rgba = (c) => {
    ctx.clearRect(0, 0, 1, 1); ctx.fillStyle = "#000"; ctx.fillStyle = c; ctx.fillRect(0, 0, 1, 1);
    const d = ctx.getImageData(0, 0, 1, 1).data;
    return [d[0], d[1], d[2], d[3] / 255];
  };
  const over = (a, b) => [0, 1, 2].map((i) => a[i] * a[3] + b[i] * (1 - a[3])).concat(1);
  const lum = (c) => {
    const [r, g, b] = c.slice(0, 3).map((v) => ((v /= 255) <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4));
    return 0.2126 * r + 0.7152 * g + 0.0722 * b;
  };
  const backdrop = (el) => { // null when an image, blend or opacity makes it unknowable
    const layers = [];
    for (let e = el; e; e = e.parentElement) {
      const s = css(e);
      if (s.backgroundImage !== "none" || s.mixBlendMode !== "normal" || +s.opacity < 1) return null;
      const c = rgba(s.backgroundColor);
      if (c[3] > 0) layers.push(c);
      if (c[3] === 1) break;
    }
    const solid = layers.length && layers[layers.length - 1][3] === 1;
    if (!solid && /dark/.test(css(document.documentElement).colorScheme)) return null;
    return layers.reverse().reduce((base, c) => over(c, base), [255, 255, 255, 1]);
  };

  // Sharing and basics
  const has = (s) => document.querySelector(s);
  const missing = [];
  if (!document.title.trim()) missing.push("title");
  if (!has('meta[name="description"][content]:not([content=""])')) missing.push("meta description");
  for (const p of ["og:title", "og:description", "og:image"]) if (!has(`meta[property="${p}"][content]:not([content=""])`)) missing.push(p);
  if (!has('meta[name="viewport"]')) missing.push("viewport");
  if (!document.documentElement.lang) missing.push("html lang");
  if (!has('link[rel~="icon"]')) missing.push("favicon link");
  add("fail", "Missing page information", missing);
  const og = has('meta[property="og:image"]')?.content;
  if (og && !/^https?:\/\//.test(og)) add("fail", "og:image must be an absolute URL", [og]);

  // Sideways scroll
  const vw = document.documentElement.clientWidth;
  const clipped = (el) => {
    for (let e = el.parentElement; e && e !== document.body && e !== document.documentElement; e = e.parentElement)
      if (css(e).overflowX !== "visible") return true;
    return false;
  };
  const all = $$("body *").filter(visible);
  const wide = all.filter((el) => el.getBoundingClientRect().right > vw + 1 && !clipped(el));
  const scrolls = document.documentElement.scrollWidth > vw + 1;
  add(scrolls ? "fail" : "review", scrolls ? "Page scrolls sideways" : "Extends past the right edge (hidden by overflow)", wide.map(name));
  if (scrolls && !wide.length) add("fail", "Page scrolls sideways", [`content is ${document.documentElement.scrollWidth}px in a ${vw}px view`]);

  // Buttons and targets
  const looksLikeButton = (el) => el.matches('button, [role="button"], input[type="submit"]') ||
    (el.matches("a") && rgba(css(el).backgroundColor)[3] > 0 && parseFloat(css(el).paddingLeft) >= 8);
  const wraps = (el) => {
    const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    while (walker.nextNode()) {
      const range = document.createRange();
      range.selectNodeContents(walker.currentNode);
      if (new Set([...range.getClientRects()].filter((r) => r.width > 1).map((r) => Math.round(r.top))).size > 1) return true;
    }
    return false;
  };
  add("review", "Button label wraps onto more than one line", $$("button, a, [role='button']").filter((el) => visible(el) && looksLikeButton(el) && wraps(el)).map(name));
  const small = $$("button, a[href], input:not([type=hidden]), select, [role='button']").filter((el) => {
    const r = el.getBoundingClientRect();
    const inline = el.matches("a") && css(el).display === "inline";
    return visible(el) && !inline && (r.width < 23.5 || r.height < 23.5);
  });
  add("review", "Tap target under 24px", small.map((el) => { const r = el.getBoundingClientRect(); return `${name(el)} ${Math.round(r.width)}x${Math.round(r.height)}`; }));

  // Text
  const texts = all.filter((el) => ownText(el) && !el.closest("svg, script, style, noscript"));
  add("review", "Text under 12px", texts.filter((el) => parseFloat(css(el).fontSize) < 12).map((el) => `${name(el)} ${css(el).fontSize}`));
  add("review", "Thin weight on small text", texts.filter((el) => parseFloat(css(el).fontSize) < 18 && +css(el).fontWeight < 400).map((el) => `${name(el)} ${css(el).fontWeight}`));
  let unknown = 0;
  const low = [];
  for (const el of texts) {
    if (el.closest(":disabled, [aria-disabled='true']")) continue;
    const bg = backdrop(el);
    if (!bg) { unknown++; continue; }
    const s = css(el), a = lum(over(rgba(s.color), bg)), b = lum(bg);
    const ratio = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05), px = parseFloat(s.fontSize);
    const need = px >= 24 || (px >= 18.66 && +s.fontWeight >= 700) ? 3 : 4.5;
    if (ratio < need) low.push(`${name(el)} ${ratio.toFixed(2)}:1, needs ${need}:1`);
  }
  add("fail", "Low text contrast", low);
  if (unknown) add("info", "Contrast to check by eye", [`${unknown} text elements over images, gradients or transparency`]);

  // Labels
  add("fail", "Image without an alt attribute", $$("img:not([alt])").map((el) => el.src.slice(-60)));
  add("fail", "Field without a label", $$("input:not([type=hidden]):not([type=submit]):not([type=button]), select, textarea")
    .filter((el) => visible(el) && !el.labels?.length && !el.getAttribute("aria-label") && !el.getAttribute("aria-labelledby") && !el.title).map((el) => `${name(el)} ${el.placeholder || el.name || ""}`));
  add("fail", "Button or link without a name", $$("button, a[href]").filter((el) => visible(el) && !el.textContent.trim() &&
    !el.getAttribute("aria-label") && !el.getAttribute("aria-labelledby") && !el.title && !el.querySelector("img[alt]:not([alt='']), svg title, [aria-label]")).map((el) => el.outerHTML.slice(0, 80)));

  // Nested corners
  const px = (v) => parseFloat(v) || 0;
  add("review", "Nested corners not concentric", all.flatMap((el) => {
    const p = el.parentElement;
    if (!p || p === document.body) return [];
    const ps = css(p), outer = px(ps.borderTopLeftRadius), inner = px(css(el).borderTopLeftRadius);
    const a = p.getBoundingClientRect(), b = el.getBoundingClientRect();
    const gap = b.left - a.left, top = b.top - a.top;
    if (outer < 4 || outer > a.height / 2 - 1 || inner < 1 || gap < 2 || gap >= outer || Math.abs(gap - top) > 2) return [];
    return Math.abs(inner - (outer - gap)) > 2 ? [`${name(el)} is ${inner}px, expected ${Math.round(outer - gap)}px`] : [];
  }));

  // Greys on different hues
  const hues = {};
  for (const el of all) for (const c of [css(el).color, css(el).backgroundColor]) {
    const [r, g, b, a] = rgba(c), max = Math.max(r, g, b), min = Math.min(r, g, b), d = max - min;
    if (a < 1 || d < 4 || d > 32 || max < 24) continue;
    const h = max === r ? ((g - b) / d) % 6 : max === g ? (b - r) / d + 2 : (r - g) / d + 4;
    const side = Math.cos(((h * 60 - 40) * Math.PI) / 180) >= 0 ? "warm" : "cool";
    (hues[side] ||= new Set()).add(`rgb(${r} ${g} ${b})`);
  }
  if (hues.warm && hues.cool) add("review", "Warm and cool greys mixed", [...[...hues.warm].slice(0, 2).map((c) => `warm ${c}`), ...[...hues.cool].slice(0, 2).map((c) => `cool ${c}`)]);

  // Alignment lines
  const edges = $$("header, section, footer, form").filter(visible).flatMap((s) => {
    const lines = new Set(texts.filter((el) => s.contains(el) && css(el).display !== "inline").map((el) => Math.round(el.getBoundingClientRect().left / 3)));
    return lines.size > 6 ? [`${name(s)}: ${lines.size} left edges`] : [];
  });
  add("info", "Many alignment lines (normal for grids)", edges);

  // Stylesheets
  const noRing = [], vh = [], allProps = [];
  let moves = false, reduced = false, unread = 0;
  const walk = (rules) => {
    for (const rule of rules) {
      if (rule.media && /prefers-reduced-motion/.test(rule.media.mediaText)) reduced = true;
      if (rule instanceof CSSKeyframesRule) { moves = true; continue; }
      const s = rule.style;
      if (s && rule.selectorText) {
        const sel = rule.selectorText.slice(0, 60);
        const off = s.outlineStyle === "none" || s.outlineWidth === "0px" || s.outline === "0px";
        if (off && !/:focus:not\(:focus-visible\)/.test(sel) && !(s.boxShadow && s.boxShadow !== "none") && !s.borderColor) noRing.push(sel);
        if (["height", "minHeight"].some((k) => /\b100vh\b/.test(s[k]))) vh.push(sel);
        if (/\ball\b/.test(s.transitionProperty) && s.transitionDuration && !/^0s$/.test(s.transitionDuration)) allProps.push(sel);
        if (s.transitionDuration && !/^0s$/.test(s.transitionDuration)) moves = true;
      }
      if (rule.cssRules?.length) walk(rule.cssRules);
    }
  };
  for (const sheet of document.styleSheets) { try { walk(sheet.cssRules); } catch { unread++; } }
  add("review", "Focus ring removed, check for a replacement", noRing);
  add("review", "100vh on phones, consider svh or dvh", vh);
  add("review", "transition: all", allProps);
  if (moves && !reduced) add(unread ? "review" : "fail", "Motion without a prefers-reduced-motion rule", ["no such rule found in readable stylesheets"]);
  if (unread) add("info", "Stylesheets that could not be read", [`${unread} from another domain`]);

  return JSON.stringify({ page: { url: location.origin + location.pathname, width: vw, dark: matchMedia("(prefers-color-scheme: dark)").matches }, ...out }, null, 2);
})();
