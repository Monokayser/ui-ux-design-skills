# Motion and feedback

Motion should explain what happened or where something went. If it does neither, leave it out.

## Decide whether to animate

**The more often something is used, the less it should animate.**

| How often | Motion |
|---|---|
| Constantly: shortcuts, command menus, typing | None |
| Many times a day: menus, tabs, toggles | 100 to 200 ms, subtle |
| Sometimes: dialogs, drawers | 200 to 300 ms |
| Rarely: first run, a big success | Room for something special |

Exits should be a little faster than entrances. Use an ease-out curve such as `cubic-bezier(0.2, 0.8, 0.2, 1)` for things entering.

## Keep it smooth

Aim for the screen's full refresh rate, normally 60 frames per second. Visible stutter means something is wrong.

- Animate `transform` and `opacity`. Avoid animating `width`, `height`, `top`, `left` and `margin`.
- Name the properties: `transition: opacity 160ms, transform 160ms`, never `transition: all`.
- Keep animated blur small and brief.
- Make animations interruptible: a second click should reverse smoothly, not wait.

## Always include reduced motion

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```

That is the safety net. Where motion carries meaning, replace it with a short fade or a clear static state.

## Patterns

**Pulse to confirm.** Confirm success where the user is looking, with a small scale pulse and a drawn check. Keep the words too, and announce them to screen readers with `role="status"`.

```css
.saved { animation: pulse 280ms ease-out; }
@keyframes pulse { 50% { transform: scale(1.04); } }
```

**Grow the same element.** When a card opens into a detail view, expand that card instead of swapping in a new one, so the eye never loses it. Use the View Transitions API (same `view-transition-name` before and after) or a shared-layout animation. The page must still work without it.

**Crossfade icons with a blur.** The two icons read as one shape changing.

```css
.icon { transition: opacity 160ms, filter 160ms, transform 160ms; }
.icon[data-hidden="true"] { opacity: 0; filter: blur(4px); transform: scale(0.9); }
```

Stack the icons in one grid cell so nothing shifts, and update the button's accessible name.

**Rubber-band the edges.** When someone drags past a limit, resist more and more, then spring back.

```js
const rubberBand = (over, size, c = 0.55) => (over * size * c) / (size + c * Math.abs(over));
```

Use it only for custom drags such as sheets and carousels. Leave normal page scrolling to the browser.

**Reveal with a mask.** For one or two key images, a clipped reveal is a stronger entrance than a fade.

```css
.reveal { animation: reveal 600ms cubic-bezier(0.2, 0.8, 0.2, 1) both; }
@keyframes reveal { from { clip-path: inset(0 0 100% 0); } to { clip-path: inset(0); } }
```

Content must be visible if scripts fail. Don't use this on the largest above-the-fold image if it delays the first view.

**Stage the focus.** When a dialog opens, dim what's behind it. Use the native `<dialog>` with `showModal()`, which also handles focus and Escape.

## Respond fast

Show a response within 400 ms, and within 100 ms for direct presses.

| Real wait | Show |
|---|---|
| Under 100 ms | The result |
| 100 to 400 ms | A pressed state straight away |
| 400 ms to a few seconds | A skeleton or progress in the final layout |
| Longer | Real progress, what's happening, and a way to cancel |

For low-risk actions such as a like, update at once and undo it with a message if the server refuses. Never do that for payments, deletions or bookings. Never fake progress.
