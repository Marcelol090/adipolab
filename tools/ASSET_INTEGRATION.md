# Asset kit v4 integration

37 individual SVG files from the supplied kit: 7 glyphs, 4 editorial illustrations, 10 neutral document identifiers, 8 desktop backgrounds and 8 hero surfaces. Glyphs use CSS masks to inherit currentColor; labels remain live HTML. Backgrounds are decorative; document colors do not indicate progress, efficacy or safety. Mobile navigation uses live controls rather than rasterized UI. The food and utensil images and unused UI surfaces remain in the original kit; no dietary or intervention workflow is added. The encrypted engine is unchanged.

QA: fixed shorthand hex parsing, square artwork aspect ratio, image load and selection checks, asset request status and existing navigation/privacy regression. CI must pass on the final commit before merge.
