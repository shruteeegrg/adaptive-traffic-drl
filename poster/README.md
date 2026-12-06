# Expo poster (A1)

`poster_A1.pdf` is the print file: one page, 594 x 841 mm (A1 portrait), vector text and charts, fonts embedded.
`preview.png` is a quick look. `poster.html` is the source page.

Rebuild after changing anything (needs Playwright with Chrome): `python poster/build.py`

- Numbers in the two charts are read from `docs/evidence/agent_by_scenario_matrix.json` and
  `docs/evidence/agent_by_scenario_confirm.json` by `charts.py`; the text is in `template.html`.
- Print notes for the shop: send the PDF as is (no scaling), flex print, no bleed is built in (the dark title band and the
  pale green band run to the page edge, so ask for a 3 mm trim tolerance or add bleed if the shop requires it).
