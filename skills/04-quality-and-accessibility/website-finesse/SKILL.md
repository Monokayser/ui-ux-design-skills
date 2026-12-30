---
name: website-finesse
description: Finishing pass that makes a website look and feel professionally designed instead of AI-generated. Covers visual craft (radii, borders, colour, gradients, shadows, type, alignment), motion and feedback, UX psychology laws, and pre-publish checks, with a script that audits the live page. Use when the user wants a site polished, refined, made to look less vibe-coded or generic, made easier to use, or checked before launch, and after building any new page or landing page.
---

# Website finesse

Take a working page from "fine" to "finished". This skill refines a design; it doesn't choose one. If the page has no visual direction yet, settle that first.

## Ground rules

- **The project's design system wins.** Read its tokens, components and existing pages first. Where a rule here conflicts with a deliberate choice, keep the choice. Add new values as tokens, not one-off numbers.
- **Fix what matters first.** Broken or unusable, then confusing, then unrefined. A perfect gradient on a page that scrolls sideways is wasted work.
- **Change only what was asked for.** Don't rewrite copy, restructure pages or add libraries as part of a polish pass. Suggest those separately.
- **Restraint.** Every rule is a fix for a specific problem. If the problem isn't there, don't add the effect.

## Workflow

### 1. Look

Open the page in a browser at 375, 768 and 1280 px wide, in dark mode too if it has one. Name the page's one main job and who it's for.

Then run [scripts/audit.js](scripts/audit.js) in the page at 375 and again at 1280: paste the file's contents into the browser's JavaScript tool or console. It returns JSON with `fail`, `review` and `info` lists. `review` items are guesses that need your eye. A clean result does not prove the page is good, because it can't judge hierarchy, wording or taste.

With no browser available, review the code and say that nothing was checked visually.

### 2. Judge the experience

Ask these before touching any styling:

1. Can a new visitor tell what this is and what to do within a few seconds?
2. Is there exactly one most prominent action per view?
3. What can be removed, given a sensible default, or done by the app instead of the user?
4. Does everything that looks alike behave alike?
5. Does every action respond at once, and does every flow end clearly?

If an answer is no, or the page has forms, pricing, onboarding, navigation or a checkout, read [references/ux-laws.md](references/ux-laws.md).

### 3. Refine

Read only what the page needs:

- [references/visual-craft.md](references/visual-craft.md): layout, colour, type, depth and images
- [references/motion-and-feedback.md](references/motion-and-feedback.md): transitions, feedback, gestures and speed

### 4. Verify

Run the audit again at both widths, take fresh screenshots and compare. Tab through the page with the keyboard. Go through the checklist below.

### 5. Report

Say what changed and why it helps visitors, most important first. List what you left alone on purpose and anything you couldn't check. If you were only asked to review, change nothing and give the findings in the same order.

## Before you publish

**Works**
- [ ] Nothing scrolls sideways at 375 px
- [ ] The keyboard focus ring is visible on every interactive element
- [ ] Text contrast is at least 4.5:1, or 3:1 for large text
- [ ] Errors, urgency and status are stated in words or icons, not only in colour
- [ ] Tap targets are at least 24 px, ideally 44 px on touch
- [ ] Motion respects `prefers-reduced-motion`

**Looks finished**
- [ ] Few alignment lines: text, icons and buttons share the same edges
- [ ] All greys share one hue
- [ ] Button labels stay on one line
- [ ] Small text is regular weight or heavier
- [ ] Nested corners are concentric
- [ ] Shadows are tinted on coloured backgrounds
- [ ] Highlights extend past the text, so the text stays aligned

**Shares well**
- [ ] Unique title and meta description
- [ ] `og:title`, `og:description` and an absolute `og:image` URL (1200 × 630)
- [ ] Favicon, `lang` attribute and viewport tag

## Example

User: "My landing page works but it looks AI-made. Fix it."

1. The audit at 375 px finds sideways scroll, a two-line button and no preview image. Screenshots show three competing buttons and mixed greys.
2. Fix the scroll, then keep one primary button and make the other two quiet.
3. Put the greys on one hue, align the hero to a single left edge, and shorten the button label.
4. Audit again, compare screenshots, and report the five changes in that order.
