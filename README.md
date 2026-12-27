<p align="center">
  <picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/banner-dark.svg"><img src=".github/assets/banner-light.svg" width="100%" alt="UI/UX Design Skills"></picture>
</p>

<p align="center">
  A curated collection that helps Claude design, build and review interfaces for web, mobile and desktop.
</p>

<p align="center">
  <a href="#install"><b>Install</b></a> ·
  <a href="#skills">Browse the skills</a> ·
  <a href="#suggested-workflow">Workflow</a> ·
  <a href="THIRD_PARTY_NOTICES.md">Credits</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Skills-22-1f2937?style=flat-square&labelColor=1f2937" alt="Skills 22">
  <img src="https://img.shields.io/badge/Claude_Code-1f2937?style=flat-square&labelColor=1f2937&logo=claude&logoColor=white" alt="Claude Code">
  <img src="https://img.shields.io/badge/Windows,_macOS,_Linux-1f2937?style=flat-square&labelColor=1f2937" alt="Windows, macOS, Linux">
</p>

**Collected and organised by S. M. Monowar Kayser** ([@Monokayser](https://github.com/Monokayser)).
The skills themselves were written by their original authors, who are credited in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Install

Clone the repository, then run the installer from its folder.

Windows (PowerShell):

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

macOS, Linux or Git Bash:

```sh
sh install.sh
```

This copies the skills to `~/.claude/skills`, where Claude Code finds them in every project. Skills you already have are skipped. To install one category, add part of its name: `-Category gsap` in PowerShell, or `sh install.sh gsap`. To replace existing copies, use `-Force` or `FORCE=1`; the old ones are backed up first.

## Skills

### 1. Design direction
| Skill | Use it for |
|---|---|
| [frontend-design](skills/1-design-direction/frontend-design/SKILL.md) | Distinctive visual direction that avoids a templated look |
| [ui-ux-pro-max](skills/1-design-direction/ui-ux-pro-max/SKILL.md) | Searchable styles, palettes, font pairings and UX rules for 23 stacks (needs Python 3) |
| [impeccable](skills/1-design-direction/impeccable/SKILL.md) | Critique, audit, polish, layout, typography and colour |

### 2. Motion and interaction
| Skill | Use it for |
|---|---|
| [emil-design-eng](skills/2-motion-and-interaction/emil-design-eng/SKILL.md) | New animations and fine interface detail |
| [apple-design](skills/2-motion-and-interaction/apple-design/SKILL.md) | Fluid, physical, Apple-style motion on the web |
| [improve-animations](skills/2-motion-and-interaction/improve-animations/SKILL.md) | Reviewing and fixing existing motion |
| [gestures](skills/2-motion-and-interaction/gestures/SKILL.md) | Drag, swipe and sheet interactions |
| [pick-ui-library](skills/2-motion-and-interaction/pick-ui-library/SKILL.md) | Choosing a UI library (runs only when you call it) |

### 3. GSAP animation
| Skill | Use it for |
|---|---|
| [gsap-core](skills/3-gsap-animation/gsap-core/SKILL.md) | Tweens, easing, stagger, reduced motion |
| [gsap-timeline](skills/3-gsap-animation/gsap-timeline/SKILL.md) | Sequenced animation |
| [gsap-scrolltrigger](skills/3-gsap-animation/gsap-scrolltrigger/SKILL.md) | Scroll effects, pinning and parallax |
| [gsap-react](skills/3-gsap-animation/gsap-react/SKILL.md) | GSAP in React and Next.js |
| [gsap-plugins](skills/3-gsap-animation/gsap-plugins/SKILL.md) | Flip, Draggable, SplitText, SVG and more |

### 4. Quality and accessibility
| Skill | Use it for |
|---|---|
| [accessibility](skills/4-quality-and-accessibility/accessibility/SKILL.md) | WCAG 2.2 audits and fixes |
| [web-design-guidelines](skills/4-quality-and-accessibility/web-design-guidelines/SKILL.md) | Reviewing UI code against Vercel's guidelines |
| [break-ui](skills/4-quality-and-accessibility/break-ui/SKILL.md) | Stress-testing UI with worst-case data |
| [fix-layout-shift](skills/4-quality-and-accessibility/fix-layout-shift/SKILL.md) | Content that jumps while loading |

### 5. Platforms
| Skill | Use it for |
|---|---|
| [ios-design-guidelines](skills/5-platforms/ios-design-guidelines/SKILL.md) | iPhone apps |
| [ipados-design-guidelines](skills/5-platforms/ipados-design-guidelines/SKILL.md) | iPad apps |
| [android-design-guidelines](skills/5-platforms/android-design-guidelines/SKILL.md) | Android apps and Material Design 3 |
| [macos-design-guidelines](skills/5-platforms/macos-design-guidelines/SKILL.md) | Mac apps |
| [mobile-native](skills/5-platforms/mobile-native/SKILL.md) | Making a web app feel native on a phone |

For Windows desktop apps, `ui-ux-pro-max` covers WPF, WinUI and UWP.

## Suggested workflow

1. **Direction:** "Design a SaaS dashboard using ui-ux-pro-max"
2. **Motion:** "Add subtle transitions with emil-design-eng"
3. **Stress test:** "Use break-ui on this card"
4. **Review:** "Run an accessibility audit", then `/impeccable polish`

## Updating

The skills are fixed copies and don't update themselves. Each folder's `SOURCE.txt` gives the original repository, path and commit to compare against.
