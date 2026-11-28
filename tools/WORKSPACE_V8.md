# Research Workspace V8
Public documentary UI only. All private encrypted content and the entire unlock script are unchanged.
## Design audit
V7 screenshots showed heavy type and repeated pastel containers, tiny raster-like editorial graphics, narrow text columns and an active navigation block spanning the whole item. The V8 uses real Phosphor icons (regular and fill), a neutral reading canvas, a singular accent surface, independent editorial artwork and structured document rows. No adherence or intervention changes.
## Reference material
- https://dribbble.com/shots/27449333-Wellness-App-Design-System-Branding-Icons-Components
- https://www.behance.net/gallery/201365757/RIFE-APP-Mental-Health-Mobile-App
- https://joy-belaouchi.com/holland-barrett
- https://goodface.agency/case/embody/
- https://developer.apple.com/design/human-interface-guidelines/icons
- https://medium.com/flo-health/empowering-users-with-knowledge-how-we-transformed-content-ux-to-better-serve-user-needs-b9e97feb7c01
- https://github.com/phosphor-icons/core/tree/2b75f3ad12b420c9504ef05df8d2564a28f8500e
Behance full Embody page returned HTTP 403; studio site and indexed image references supplied supporting context. Not a pixel-perfect clone.
## Source provenance
22 Phosphor SVGs checked against the pinned upstream Git tree; all Git blob hashes identical. Original MIT license retained. Four separate original editorial SVGs have no labels embedded. V4 and V7 archives remain intact.
## Visual QA
First real V8 capture showed the bottom navigation covering the lower home exploration cards on a 390x844 viewport. Refined the feature grid, header, art area and secondary card sizes. Added computed-style gates for gap, radius and elevation; a viewport-based check that the full exploration cards fit above navigation; selected/unselected icon masks; keyboard skip link staying in the current tab. Production release requires both browser and structural checks.