<p align="center">
  <picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/banner-dark.svg"><img src=".github/assets/banner-light.svg" width="100%" alt="UI/UX Design Skills"></picture>
</p>

<p align="center">
  286 skills that help Claude design, build and review interfaces, plan, test and ship software, and work on SEO, writing and research.
</p>

<p align="center">
  <a href="#install"><b>Install</b></a> ·
  <a href="CATALOG.md">Browse all skills</a> ·
  <a href="#suggested-workflow">Workflow</a> ·
  <a href="THIRD_PARTY_NOTICES.md">Credits</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Skills-286-1f2937?style=flat-square&labelColor=1f2937" alt="Skills 286">
  <img src="https://img.shields.io/badge/Claude_Code-1f2937?style=flat-square&labelColor=1f2937&logo=claude&logoColor=white" alt="Claude Code">
  <img src="https://img.shields.io/badge/Windows,_macOS,_Linux-1f2937?style=flat-square&labelColor=1f2937" alt="Windows, macOS, Linux">
</p>

**Collected and organised by S. M. Monowar Kayser** ([@Monokayser](https://github.com/Monokayser)).
Almost all of the skills were written by other authors, who are credited in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Install

Clone the repository, then run the installer from its folder.

**Installing by category is recommended.** Claude reads a short description of every installed skill, so all 286 at once can crowd out the ones you need.

Windows (PowerShell):

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1 -Category design-direction
```

macOS, Linux or Git Bash:

```sh
sh install.sh design-direction
```

Use any part of a category name from the table below, or leave it out to install everything. Skills are copied to `~/.claude/skills`, where Claude Code finds them in every project. Skills you already have are skipped. To replace existing copies, use `-Force` or `FORCE=1`; the old ones are backed up first.

## Skills

| Category | Skills | What it covers |
|---|---|---|
| [1. Design direction](CATALOG.md#1-design-direction) | 14 | Overall look and feel, page design and prototyping |
| [2. Motion and interaction](CATALOG.md#2-motion-and-interaction) | 10 | Animation, gestures and interface detail |
| [3. GSAP animation](CATALOG.md#3-gsap-animation) | 8 | Official GSAP skills for web animation |
| [4. Quality and accessibility](CATALOG.md#4-quality-and-accessibility) | 7 | Finishing touches, reviews, testing and WCAG checks |
| [5. Platforms](CATALOG.md#5-platforms) | 6 | iPhone, iPad, Android, Mac and mobile web |
| [6. Brand and visual assets](CATALOG.md#6-brand-and-visual-assets) | 10 | Logos, brand systems, banners, slides and art |
| [7. UI design](CATALOG.md#7-ui-design) | 19 | Colour, type, spacing, layout and visual perception |
| [8. Interaction design](CATALOG.md#8-interaction-design) | 22 | Forms, navigation, feedback and the laws of UX |
| [9. Design systems](CATALOG.md#9-design-systems) | 11 | Tokens, components, themes and governance |
| [10. Design research](CATALOG.md#10-design-research) | 14 | Interviews, personas, surveys and synthesis |
| [11. UX strategy](CATALOG.md#11-ux-strategy) | 12 | Briefs, principles, metrics and vision |
| [12. Prototyping and testing](CATALOG.md#12-prototyping-and-testing) | 10 | Wireframes, flows and usability tests |
| [13. Visual critique](CATALOG.md#13-visual-critique) | 7 | Focused critiques of a rendered screen |
| [14. Design ops](CATALOG.md#14-design-ops) | 16 | Handoff, reviews, case studies and team process |
| [15. SEO](CATALOG.md#15-seo) | 34 | Audits, content, schema, local and technical SEO |
| [16. Marketing and copy](CATALOG.md#16-marketing-and-copy) | 6 | Copywriting, conversion and experiments |
| [17. Academic and human writing](CATALOG.md#17-academic-and-human-writing) | 16 | Papers, peer review, citations and natural prose |
| [18. Research and analysis](CATALOG.md#18-research-and-analysis) | 23 | Literature, sources, data and evidence |
| [19. Development](CATALOG.md#19-development) | 8 | React, React Native, Vercel and MCP |
| [20. Work and learning](CATALOG.md#20-work-and-learning) | 3 | Internal communication and learning aids |
| [21. Software engineering](CATALOG.md#21-software-engineering) | 30 | Planning, testing, debugging, review, architecture, security and release |

See [CATALOG.md](CATALOG.md) for every skill with a short description.

### Good starting points

| Goal | Skills |
|---|---|
| Design a new interface | `frontend-design`, `ui-ux-pro-max`, `impeccable` |
| Start from a proven look | `design-md-library` |
| Add motion | `emil-design-eng`, `gsap-core` |
| Polish a website before launch | `website-finesse` |
| Check quality | `accessibility`, `web-design-guidelines`, `break-ui` |
| Plan and build a feature | `brainstorming`, `writing-plans`, `test-driven-development` |
| Fix and review code | `systematic-debugging`, `code-simplification`, `differential-review` |
| Build for a platform | `ios-design-guidelines`, `android-design-guidelines`, `macos-design-guidelines` |

### Made for this collection

These three were written by S. M. Monowar Kayser for this repository.

| Skill | What it does |
|---|---|
| [`website-finesse`](skills/04-quality-and-accessibility/website-finesse/SKILL.md) | Takes a working website to a professional finish: visual detail, motion, UX laws and launch checks, with a script that audits the live page |
| [`design-md-library`](skills/01-design-direction/design-md-library/SKILL.md) | Looks up design systems from 130+ well-known sites and adapts them to your own design |
| [`human-writing`](skills/17-academic-writing/human-writing/SKILL.md) | Makes writing sound natural in English, Bangla or a mix of both |

### Skills that need extra setup

- **Design library:** `design-md-library` downloads its 134 reference design systems (about 4 MB) the first time you use it. Their licence does not allow republishing them here.
- **SEO:** install the whole `seo` category, because the skills share files. The scripts also need the Python packages in `seo/requirements.txt`; see [claude-seo](https://github.com/AgriciDaniel/claude-seo).
- **Academic pipeline:** `academic-paper`, `academic-paper-reviewer`, `academic-pipeline`, `deep-research` and `sr-screener` expect a copy of [academic-research-skills](https://github.com/imbad0202/academic-research-skills) in your home folder.
- **Software engineering:** install the whole `software-engineering` category, because several of its skills hand over to each other.
- **Figma:** not included, because its terms do not clearly allow redistribution. Get the skills from [Figma's repository](https://github.com/figma/mcp-server-guide).

## Suggested workflow

1. **Direction:** "Design a SaaS dashboard using ui-ux-pro-max"
2. **Motion:** "Add subtle transitions with emil-design-eng"
3. **Stress test:** "Use break-ui on this card"
4. **Finish:** "Polish this page with website-finesse"
5. **Review:** "Run an accessibility audit"

## Updating

The skills are fixed copies and don't update themselves. Each folder's `SOURCE.txt` gives the original source and, where recorded, the commit to compare against.

## Licences

Each skill keeps its own licence. Most are MIT or Apache 2.0, but a few are for **non-commercial use only**. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) before using them commercially.
