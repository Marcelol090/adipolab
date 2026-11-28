# Cycle Experience 3.0 — research UI design record

## Reference and adaptation
- [Flo Cycle Widgets](https://medium.com/flo-health/how-we-evolved-and-enriched-the-main-screen-of-the-flo-app-part-2-cycle-widgets-b73d5ccb948d): persistent scrollable overview rather than ephemeral stories.
- [Flo Daily Insights](https://medium.com/flo-health/how-we-evolved-and-enriched-the-main-screen-of-the-flo-app-part-1-stories-cee6f4035e5): contextual content entry points.
- [Neuron Flo](https://www.neuronux.com/flo): overview and separate details for reports.
- [Flo Content UX](https://medium.com/flo-health/empowering-users-with-knowledge-how-we-transformed-content-ux-to-better-serve-user-needs-b9e97feb7c01): question-oriented navigation.
- [Flo DS 1](https://medium.com/flo-health/flo-design-system-part-1-1eb8b731a48c) and [DS 2](https://medium.com/flo-health/flo-design-system-part-2-0848c4623081): semantic tokens, consistency across themes.
- [Emotional design interview](https://blog.readymag.com/how-womens-health-app-flo-builds-confidence-and-trust-925d748f33df/): clear contextual communication and transparent evidence.

## Implementation
One shared CSS source, four independently addressable views (overview/history/interpretation/audit), hash-based navigation with native browser history, persistent selected document within the current page, native expandable answers, no external assets, telemetry or personal data storage. Four original SVG illustration motifs (document, book, magnifier, shield) use a common 160×136 viewBox and preserve aspect ratio. Illustration colors are separate from semantic text colors. Mobile navigation is bottom-fixed and desktop navigation is sticky. Layout uses 4px rhythm, 12/16/24px component radii and a 680px breakpoint. These are authored tokens, not proprietary Flo measurements. No copied Flo imagery.

## Quality gates
Browser regression covers four views across 320/390/768/1440 widths and both color schemes, 13 token contrast pairs per theme at WCAG AA 4.5:1, SVG aspect ratios, touch target height, selection state, direct links, browser history, no external requests and no local/session storage. CI must complete on the exact proposed commit before release. This does not constitute pixel-level verification against Flo's private source or validation of the private AdipoLab engine.

## Scope
The public documentary UI does not provide treatment schedules, doses, predictions, adherence prompts, or progression targets. The encrypted private engine has not been opened or changed.
