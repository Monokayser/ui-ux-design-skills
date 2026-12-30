# Visual craft

Values are starting points. Use the project's own tokens where they exist.

## Layout

**Use fewer alignment lines.** Draw an imaginary vertical line at the left edge of every text block, icon and button. Each extra line makes the layout look messier. Aim for one or two per section, and don't mix centred and left-aligned text in one block.

**Let highlights stick out.** When a row or word gets a background, the background should grow outward and the text should stay put.

```css
.nav a { padding: 8px 12px; margin-inline: -12px; border-radius: 8px; }
```

Leave room in the container for the overhang, or it causes sideways scroll.

**Hang opening quote marks** outside the text edge on large quotes, so the letters align.

```css
blockquote { text-indent: -0.45em; } /* tune to the font */
```

`hanging-punctuation: first` does this properly, but only Safari supports it.

**Stop sideways scroll at its cause.** The usual culprits are fixed widths, `100vw`, long words, wide tables, and flex or grid children that need `min-width: 0`. Don't hide it with `overflow-x: hidden` on the body; that also breaks `position: sticky`.

**Size full-height sections by purpose.**

| Use | Unit |
|---|---|
| Hero or landing section | `min-height: 100svh`: always fits and never jumps |
| App shell, or a fixed overlay that must fill the screen | `100dvh`: follows the browser bars, so content can shift while scrolling |
| Older browsers | Put a `100vh` line before either one |

**Keep button labels on one line** with `white-space: nowrap`. Shorten the label first, because a long unwrapped one can overflow a phone.

## Shape and depth

**Make nested corners concentric.** Inner radius = outer radius − the gap between them.

```css
.card { --r: 20px; --p: 8px; border-radius: var(--r); padding: var(--p); }
.card > .media { border-radius: max(0px, calc(var(--r) - var(--p))); }
```

If the gap is larger than the radius, the corners no longer relate, so use a normal small radius.

**Use translucent borders,** which adapt to whatever is behind them.

```css
:root { --border: rgb(0 0 0 / 0.12); }
[data-theme="dark"] { --border: rgb(255 255 255 / 0.12); }
```

Input borders that are the only sign of a field need 3:1 contrast, so make those stronger.

**Tint shadows.** Grey shadows look dirty on colour. Use a darker, less vivid version of the background's hue.

```css
.on-orange { box-shadow: 0 8px 24px oklch(0.45 0.12 45 / 0.35); }
```

**Show depth in dark mode with lighter surfaces.** Shadows barely show on dark. Raise lightness a little per level, for example `oklch(0.18 …)` for the page, `0.22` for cards and `0.26` for menus.

## Colour

**Build palettes in OKLCH.** Equal lightness values look equally light, which isn't true of HSL. Keep hue steady, step the lightness, and reduce chroma near white and black. Contrast still has to be measured.

**Keep all greys on one hue.** Mixing warm and cool greys is a common sign of an unplanned design. Pick one hue and a very low chroma, such as `oklch(L 0.01 60)`, for every neutral.

**Interpolate gradients in a perceptual space** so the middle doesn't go grey.

```css
background: linear-gradient(90deg, blue, orange);            /* fallback */
background: linear-gradient(90deg in oklch, blue, orange);
```

`oklch` travels around the hue wheel, so distant colours can pass through unexpected ones. If that happens, use `in oklab`.

**Ease fades.** A straight fade to transparent leaves a visible line where it ends. Add stops that follow a curve.

```css
background: linear-gradient(to top,
  rgb(0 0 0 / .72) 0%, rgb(0 0 0 / .56) 20%, rgb(0 0 0 / .33) 42%,
  rgb(0 0 0 / .14) 64%, rgb(0 0 0 / .04) 83%, transparent 100%);
```

**Never rely on colour alone.** Write "Overdue: was due 9 Aug", not just a red date.

## Type and icons

- **Small text:** no weights under 400 below about 18 px. Avoid body text under 16 px and anything under 12 px.
- **Codes and IDs:** use `font-variant-numeric: slashed-zero` so 0 and O differ. The font must support it. Use `tabular-nums` for columns of numbers and changing values.
- **Icons:** match stroke width to the neighbouring text. As a guide, 1.5 px beside regular text and 2 to 2.5 px beside bold, at 20 to 24 px. Use one icon set.

## Images and overlaps

**Fade carousel edges** to hint that there's more.

```css
.carousel { mask-image: linear-gradient(90deg, transparent, black 15% 85%, transparent); }
```

At the start or end of the list, drop the fade on that side so the first and last items aren't dimmed. Never fade a focused item.

**Blend away white product backgrounds** with `mix-blend-mode: multiply` on a light, plain surface. It darkens the product slightly and fails on dark backgrounds, so use a transparent image there.

**Fade overlapping items as a group.** Put `opacity` on the parent, not on each avatar, or the overlaps show through.
