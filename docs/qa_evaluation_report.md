# Signal Studio – QA and User Experience Evaluation

Evaluator role: QA engineer acting as a prospective client (Traffic Police / Department of Roads, Nepal).
Build tested: branch `impact-report`, commit `4758d94`, served at http://127.0.0.1:8000/, Chrome (Playwright, desktop 1440 px, tablet 768 px, phone 390 px).
Data: test data only. Day plans were run with the built-in sample traffic. Impact-check counts were invented test numbers.

Labels used: **[Confirmed]** reproduced in the browser or API; **[Observed once]** seen once, not re-checked; **[Assumption]** reasoning, not tested.
Type: **Bug** = technical defect; **UX** = usability issue; **Req** = business requirement or missing capability.

---

## 1. Executive summary

Signal Studio is a simulation-based advisor. The client describes a junction, enters vehicles per hour for parts of the day, and gets a recommended signal timing per part of the day with the expected reduction in waiting. After the change they can enter their own counts to check whether the prediction held. It runs locally in a browser.

For a first-time official the product is understandable, and the wording is plain. The recommendation screen, the written report and the "Did it work?" check are strong. The main weaknesses are **trust and operations**, not looks:

- the sensor-based timing contradicts a pedestrian-safety statement shown to the user;
- there is no way to save, name or reopen a plan, and a refresh loses it;
- some inputs are silently changed;
- the written report is far more technical than the app and has no junction name, date or author;
- every claim rests on a simulator whose link to real Kathmandu traffic is not shown.

Verdict: **conditional yes for a pilot with an engineer supervising, not yet for procurement** (section 10).

## 2. Overall assessment

| Area | Rating | Note |
|---|---|---|
| First-time clarity | Good | Home explains what it does in three steps. "Plan the day" is a guided 3-step form. |
| Functional stability | Good | 0 console errors across all flows. Bad text input is rejected by the API with clear messages. |
| Input validation | Fair | Green times and hours are validated. Traffic numbers and hour values are not (see B-1, B-2). |
| Trust and transparency | Fair | Good limits and "preliminary" labelling. Simulator basis and real-world validity not explained. |
| Operational fit | Weak | No save/history, no multi-junction view, no import, single-lane four-way junction only. |
| Accessibility and mobile | Fair | No horizontal overflow at 390 px. Some overlap and missing skip link. |

## 3. User journey and observations

1. **Home.** Title and a safety note ("Advice from a simulation. An engineer should review it before anything changes at a junction."). Two entry cards (Plan the day, Live demo), a 3-step "How it works" and three headline results (32 of 32 periods, 39% and 56% less waiting). Navigation has three items and is easy to follow. No console errors.
2. **Plan the day, step 1 (junction).** Choice of "One road at a time" (labelled the usual Kathmandu arrangement) or "Opposite roads together". Four green-time boxes show the full round (172 s) and the wait on red (129 s) with a colour bar. Green 0, -5, 3 and 999 are rejected with "Each green must be a whole number of seconds from 5 to 180" and Next is blocked. 14 and 15 are accepted. **Observed:** after entering 3, the round and red figures stay at the last valid value (172 s) while the error is shown.
3. **Step 2 (traffic).** Table is pre-filled with a typical weekday (Night 200, Morning 1,200, Midday 800, Evening 1,200 vehicles/hour in total). Buttons: "Fill in a typical weekday", "Start over", "+ Add a part of the day", delete per row. Hours are optional and weight the day.
   - Hours "banana" and "22-6" are rejected with a clear message.
   - All-zero rows are rejected ("Night has no vehicles. Enter at least one road.").
   - Out-of-range traffic numbers and impossible hours are not rejected (B-1, B-2).
   - "Start over" refills two rows named "Part 1"/"Part 2" with 100 on every road instead of emptying the table (U-4).
4. **Step 3 (review).** Summary cards for the junction and the traffic, and a choice of test depth (Quick 10 runs, Standard 30, Thorough 100) with a time estimate. A Quick run with 4 parts finished in 86 s against the "about 2 minutes" estimate.
5. **Results.** Headline ("Change the timing in 3 of 4 parts of the day... about 42% less waiting... about 50% with vehicle sensors"), three tiles, bar chart, a "Before you apply it" checklist (confidence, pedestrians, order of greens, engineer review) and a table of recommended greens with coloured blocks. Reads well.
6. **Did it work?** Explains how to count (5 or more counts, 10 is better), pick what was applied, enter counts per part of the day. Blank submit gives "Not enough counts yet". Through the API: a 51% drop gave "matches", unchanged counts "no change", doubled counts "worse, consider restoring the old timing", letters and negative numbers were rejected with clear messages.
7. **Full report** (new tab, `/api/day/<id>/report.html`). Complete and printable, but see R-1 to R-4.
8. **Live demo.** Traffic step with five presets, per-road counts, vehicle mix (motorcycles 62%, cars 22%, buses 8%, light goods 8%), turning shares, junction load. Watch step shows two junctions side by side with live counters and a chart (about 3 minutes at normal speed). The result says "68% fewer vehicles waiting (4.6 vs 14.3)". The next screen repeats it on many random runs and then offers an optional training step.
9. **Training step (not run).** Text read from the page only; see U-8.
10. **Server edges.** Unknown URL gives 404. Unknown plan id gives 404. Path traversal attempt gave 404. A malformed request gets a structured error. No authentication exists anywhere.

## 4. Issue and bug log

### High

**S-1 Pedestrian-safety statement contradicts the sensor timing** [Confirmed] (Bug/content)
- Location: Results "Before you apply it", home page footnote, written report.
- Issue: the results checklist says "every green is at least 15 s so people can cross". The same plan's sensor option ("smart timing") is defined in the advice data and the report as holding each green for **at least 5 s** (`min 5, max 90`). In the live demo the smart timing switched 162 times in a 30-minute run against 41 for the fixed timer (one run).
- User perspective: an official could sign off a timing believing no green is shorter than 15 s. A 5 s green is not enough for pedestrians to cross.
- Expected: the sensor option respects the same 15 s floor, or the checklist states clearly that it does not.
- Recommendation: apply the 15 s floor to the density rule, re-run the evaluation, and show the actual minimum for each option. Mention how often the lights change, since frequent switching confuses drivers.

### Medium

**B-1 Traffic numbers outside the allowed range are silently changed** [Confirmed] (Bug)
- Location: Plan the day, step 2.
- Issue: the boxes allow 0 to 1500 but no error is shown. East = -100 was treated as 0, 999999 as 1,500, 1501 as 1,500 and 12.5 as 13. The review step then shows the changed total.
- User perspective: a typing slip (an extra zero) quietly produces a different plan and the user is never told.
- Expected: the same inline red message as the green-time boxes.
- Recommendation: validate on leaving the field and on Next; do not clamp silently.

**B-2 Impossible or reversed hours are accepted** [Confirmed] (Bug)
- Location: step 2, "Hours" field.
- Issue: "25:00-26:00" and "10:00-09:00" pass and appear in the review step as entered. Only text that is not hours at all is rejected.
- Expected: reject hours past 24:00; accept 22:00-06:00 (overnight) but flag one that makes no sense.

**U-1 A finished plan is lost on refresh and cannot be reopened** [Confirmed] (UX/Req)
- Issue: after a 90-second run, reloading the page or revisiting "Plan the day" shows the empty form. The result is still stored on the server (the plan id works) but there is no list of past plans and the address bar never shows the id.
- User perspective: an official who accidentally refreshes, or returns the next day to enter "after" counts, must repeat the whole analysis.
- Recommendation: put the plan id in the address (bookmarkable), and add a "Saved plans" list with name, date and status.

**R-1 The report has no junction name, date, author or version** [Confirmed] (UX/Req)
- Issue: report title is "Signal timing plan for the day: my_day" and "generated by traffic-drl". The user cannot name the junction, and nothing is dated.
- User perspective: a document for a file or a committee must say which junction, when, and who prepared it.
- Recommendation: add junction name, location, preparer and date fields; print them in the header.

**R-2 The report uses much more technical language than the app** [Confirmed] (UX)
- Examples: "load 0.11", "± 0.0", "p < 0.05", "statistically significant", "density rule", "vehicle-actuated controller", "custom logic that an engineer would have to adapt".
- User perspective: the app was rewritten in plain words, but the document that gets handed to decision-makers was not.
- Recommendation: plain-language version first, technical appendix second.

**R-3 The report calls a 53% improvement "small"** [Confirmed] (UX)
- Location: evidence table, Night row: "Re-timed fixed plan -53% small", while the recommendation is "Keep the current plan".
- User perspective: contradictory. The reason (under 2 vehicles waiting, so not worth changing) is only in a footnote about the rule.
- Recommendation: use wording such as "too little traffic to matter".

**R-4 Inconsistent guidance on how long to wait before checking** [Confirmed] (UX)
- "Did it work?" says come back "after a few days". The report says count for "at least two weeks after". The count tab asks for counts "every few minutes", which is a significant staffing burden that is not acknowledged.
- Recommendation: one consistent instruction, with an estimate of staff time.

**T-1 Trust: no explanation of what the numbers are based on** [Confirmed absence] (Req/UX)
- The home page headlines "32 of 32 periods", "39%" and "56%". A footnote (small text) says these are simulated and refers to a file path, `docs/results_day_plan.md`, which an official cannot open. Nothing says whether the simulator was checked against real Kathmandu counts, where the 62/22/8/8 vehicle mix comes from, or what "load 0.56 comfortable" is based on.
- Recommendation: a plain "How we tested this and what it cannot tell you" page; remove file paths from user-facing text.

### Low

**U-2 Disabled steps give no reason** [Confirmed]: in the live demo, "Is it really better?" and "Train an agent" are greyed and unclickable without any hint that earlier steps come first.

**U-3 Round and red figures go stale while an error is shown** [Observed]: see journey item 2.

**U-4 "Start over" refills the table with placeholder data (Part 1, Part 2, 100 each)** [Confirmed]: sample numbers can be run as if real. The default weekday data has the same risk; the review step does not say "example data".

**U-5 Live-demo illustration overlaps at 390 px** [Observed once]: the West and East boxes overlap in the junction picture, and "Junction load" showed "—" with an empty bar in the phone screenshot while the desktop showed 0.56. The top navigation is cut off at "Live demo" but scrolls sideways.

**U-6 Accessibility** [Confirmed]: there is no "skip to content" link, and the page has six `h1` elements (the other screens are hidden but present). Tab order on the home page works. The screen reader was not tested.

**U-7 Impact check: all-zero counts give "no change" with no warning** [Confirmed via API]: zeros before and after are meaningless, but the answer reads like a real finding.

**U-8 Training screen is jargon** [Confirmed from page text]: "seeds", "episodes", "learns from the density rule's demonstrations", "trial and error", "About 18 minutes on a laptop". It is meaningless to the target user and is optional. Consider hiding it for client accounts.

**B-3 Error text prints a Python list** [Confirmed via API]: "no period called ['Lunch'] in the day plan". The browser form builds period names itself, so users would not normally see it.

## 5. Usability and navigation concerns

- Three-item navigation, two clear start cards and a stepper make the first minute easy; this is the best part of the UX.
- "Live demo" and "Plan the day" are two ways to do similar things with different inputs. A new user may not know which one produces advice for their junction. The home page says so, but the cards are the same size.
- "Did it work?" is a tab inside the result, so it is invisible once the result is lost (see U-1). It is the product's best differentiator and is hard to find.
- Terms to explain or replace: "smart timing", "density rule", "detectors/sensors", "preliminary", "load", "cycle".
- Time estimates are accurate (86 s measured against 2 min stated for a Quick run).

## 6. Real-world applicability for government authorities

- **Fits:** one-road-at-a-time phasing, motorcycle-heavy mix, and a Webster-style retiming that needs no new hardware ("timer change only") match how many Kathmandu junctions are run.
- **Does not fit yet:** a single lane per road on a four-way junction only; no pedestrians, crossings, left-turn lanes, buses stopping, or emergency vehicles; no coordination between neighbouring junctions; no police-controlled manual overrides. Many real junctions will not fit the model, and the product does not say so up front.
- **Counting burden:** the check needs counts "every few minutes" at several hours a day. The department may not have the staff for this. Alternatives such as a camera or a spreadsheet upload are not offered.
- **Accountability:** no users, no login, no roles, no log of who ran or approved what. Government procurement will ask for this.
- **Language:** English only. Nepali is likely to be expected.

## 7. Missing features and opportunities

Not tested or not present (labelled as requirements, not bugs):

1. Saved plans, junction naming, address-bar links, history.
2. Import of counts from a spreadsheet; export of results to PDF/Excel from the app (the HTML report can be printed).
3. A portfolio view of many junctions.
4. Pedestrian and cyclist modelling; turn-lane and multi-lane layouts; three-leg and five-leg junctions.
5. Nepali language and local units/date formats.
6. Login, roles (analyst, approving engineer), audit trail.
7. Steps to load the timing into a real controller (the report says an engineer must adapt it).
8. A "what this cannot tell you" page and a link to the validation evidence.
9. A cost/benefit view (fuel, time, emissions) that officials use to justify spending.

## 8. Positive observations

- Plain-language headline: "Change the timing in 3 of 4 parts of the day... about 42% less waiting".
- A safety note on every screen; "preliminary" is shown when only 10 runs were used.
- "Keep today's timing - already fine for this traffic" is shown when a change is not worth it. This is honest and builds trust.
- Per-part-of-the-day recommendations in a clear table with coloured green blocks.
- The impact check compares the real result with the prediction, and says "worse, consider restoring the old timing". Few tools do this.
- Good validation messages for greens, hours text and the "Did it work?" counts.
- Fast enough: 86 s for a Quick day plan, about 3 minutes for the live demo.
- Stable: no console errors in any flow tested; 404s and bad requests handled safely.
- Responsive: no horizontal scrolling at 768 and 390 px on the pages checked.

## 9. Recommendations by priority

**Do before any client sees it**
1. S-1: make the sensor timing respect the 15 s minimum (or state the true figure everywhere).
2. B-1 / B-2: validate traffic numbers and hours; never change input silently.
3. U-1: keep plans after a refresh (address with id, saved list).
4. R-1: junction name, date, preparer in the report.

**Before a pilot**
5. R-2 / R-3 / R-4: plain-language report, consistent follow-up guidance.
6. T-1: "How we tested this" page; remove file paths from user-facing text.
7. State plainly which junctions the tool supports.

**Later**
8. Login and roles, Nepali language, spreadsheet import, junction portfolio, pedestrian modelling.
9. Low items U-2 to U-8, B-3.

## 10. Final verdict

**As a pilot, yes; as a purchase, not yet.**

Why yes: a department with no sensors can get a defensible re-timing per time of day, an honest "leave it alone" where nothing helps, and a way to check afterwards whether it worked. That is useful, and it is easier to understand than I expected.

Why not yet: (1) the one safety statement I could test contradicts the product's own data; (2) I cannot save, name or reopen a plan; (3) every number comes from a simulator that is not shown to match real traffic; (4) it supports one simple junction type and I could not tell from the screens when my junction would not fit; (5) there are no accounts or audit trail. I would want an engineer to review each recommendation and a trial at one junction with real counts before expanding.

Questions I would ask the vendor: Was the simulator checked against real Nepali counts? Who owns the advice if a change makes things worse? What happens to our data? Can it run offline? What does it cost to adapt to our controllers? What about junctions with pedestrians or buses stopping?

## 11. Follow-up testing (items first listed as "not tested")

All of these were run afterwards, on the same build, in Chrome unless stated.

| Area | What was done | Result |
|---|---|---|
| Opposite roads together, day plan | Full run at Standard depth (30 runs per option), 4 parts of the day, default traffic | Worked. 210 s against "about 3 minutes". Result: 0 of 4 parts need a timer change, 28% less waiting with sensors. Order of greens correctly shown as "North + South / East + West". |
| Opposite roads together, live demo | Watch step, then Standard evaluation (3 controllers) | Worked. Watch: 73% fewer waiting. Evaluation: smart timing -76%, trained agent -70%, both "Better". The evaluation took about 215 s against "about 2 minutes" (other test jobs were running at the same time). |
| Thorough depth (100 runs), day plan, one road at a time | Full run | Worked. 676 s (11 min) against "about 9 minutes" (other test jobs were running at the same time). Same headline as Quick (42% / 50%), now labelled "firm". The result is stable between Quick and Thorough, which is a good sign. |
| Training | Opened the step (offered only on the opposite-roads layout; hidden and disabled with no explanation on the one-road layout). Ran 20 episodes, 1 seed. Also tested Cancel. | Cancel works but takes 30-40 s to take effect and only says "Cancelling...". Training finished in 110 s against "about 2 minutes". Result table is honest: trained agent 1.6, fixed timer 3.8, density rule 0.9. The trained agent then appears first in the comparison list. The default (120 episodes, 3 seeds, "about 18 minutes") was not run. |
| "Did it work?" in the browser | Bad letters, 3 counts only, good counts with "Smart timing with sensors", counts with traffic 133% above plan, then opened the impact report | All correct: error "'a' is not a number"; "Need more counts"; "Traffic was different from the plan" with the traffic shift shown. Switching to sensors correctly adds the Night row. The impact report opens and reads clearly. |
| Printing | Printed the day report to A4 in Chrome | 3 clean pages, tables intact. No page numbers, no signature or approval block, no date. |
| Other browsers | Firefox 159 and WebKit 27.2 (the Safari engine): home, 3-step wizard, validation, live demo traffic page | Same behaviour and layout as Chrome, no console errors. Real Safari on a Mac and Edge were not run. |
| Accessibility (partial) | Read the accessibility tree and ARIA attributes, keyboard tab order, focus ring, 200%-zoom proxy (720 px) | See A-1 to A-4. No real screen reader (VoiceOver, NVDA) was used. |

### New issues from the follow-up

**A-1 Selected state of toggle buttons is not announced** [Confirmed] (Medium, accessibility)
- "One road at a time / Opposite roads together" and the Quick/Standard/Thorough buttons show their selection only by colour (a CSS class). They have no `aria-pressed` or `aria-checked`, so a screen reader reads two identical buttons.
- Recommendation: use `aria-pressed`, or real radio inputs.

**A-2 Progress bars have no role** [Confirmed] (Low): the bars for the day plan, evaluation and training have no `role="progressbar"` or value. The text line beside them is not announced as it changes (the toast and error regions are announced).

**A-3 Report tables have no header scope, and the report overflows a phone** [Confirmed] (Low): 0 of the table headers have `scope`; at 390 px the report is 473 px wide, so it scrolls sideways. Officials will open it from email on a phone.

**A-4 Positive: keyboard and focus** [Confirmed]: all controls can be reached by keyboard, the focus ring is 2 px solid, the stepper marks the current step (`aria-current="step"`), the nav marks the current page, error messages use `role="alert"`, and nothing overflows at the 720 px zoom proxy.

**N-1 Internal model names in the agent list** [Confirmed] (Low): the live demo's "Trained agent" dropdown lists "Specialist: dqfd_tidal", "dqh_r2", "dqk_peak" and so on, and the trained one is labelled "my_junction_20261206_104230". These mean nothing to an official.

**N-2 Training result screen shows internal terms** [Confirmed] (Low, extends U-8): "selection seeds (20000+)", "0 (chosen)", and "evaluate on fresh seeds (traffic-drl advise)", which refers to a command line the user does not have.

**N-3 Progress gives no sign of life for long runs** [Confirmed] (Low): during the 11-minute Thorough run the text read "0 of 4 parts of the day finished" for more than 10 minutes. A user cannot tell a slow run from a stuck one. Estimates were 15-25% short when other jobs ran at the same time; the page does not warn that other users or jobs slow it down.

**N-4 Cancel feedback** [Confirmed] (Low): "Cancelling..." stays for 30-40 s with no explanation, and the progress panel remains. A second click is possible and not harmful, but looks unresponsive.

**N-5 Headline wording when traffic differed** [Confirmed] (Low): if the only counts entered show "Traffic was different from the plan", the headline still says "Not enough counts yet to say whether the change worked". The real reason is different traffic, not too few counts.

**N-6 S-1 also applies to the opposite-roads layout** [Confirmed]: the day-plan result for that layout shows "every green is at least 15 s" while the sensor option uses a 5 s minimum, the same contradiction as before. The live-demo "What to set" table also lists minimum green 5 s.

### Corrections to the first pass

- The first version of this report said the training, opposite-roads, depth, print, browser and accessibility checks were untested. They are now covered above.
- In the first pass I wrote that "Start over" leaves the table filled with placeholder rows; that is still true. I also noted "Junction load" showed "—" on the phone screenshot; on desktop in Firefox, WebKit and Chrome it showed 0.56 each time, so I now consider that a timing artefact of the screenshot and have downgraded it.
- My own test scripts twice waited on the wrong page element and appeared to hang. That was a testing mistake, not an app bug, and is not in the issue log.

## 12. Fix status (second pass)

Fixed and re-tested in the browser (Chrome) and with new automated tests (286 tests pass).

| ID | What was done |
|---|---|
| S-1 | **Cause found:** the simulation already ran the smart timing with a 15 s minimum green; the report and result screen showed the default 5 s because the wrong rule was recorded. The recorded rule is now the one that was simulated, saved plans are corrected when they are opened, and the report states the minimum for both options. The live demo (which uses a 5 s minimum) now says so in its limits and points out that it changes road more often than a fixed timer. |
| B-1 | Traffic numbers are checked when you leave a box and on Next: whole numbers from 0 to 1,500, no blanks. Nothing is changed silently. The bad box is marked, focused and explained. |
| B-2 | Hours must be two real times of the day, not equal, at most 16 hours or the whole day (22:00-06:00 across midnight is fine). The same rule is enforced on the server, which used to drop the weighting silently for unreadable hours. |
| U-1 | A plan's id is in the address (`#plan=...`), so refresh and bookmarks bring the plan back. The server also reloads finished plans from disk after a restart. Plan the day, step 1, lists saved plans (newest 5, "show older") with an Open button. |
| R-1 | New optional "Junction name" and "Prepared by" fields. The report header shows name, preparer, date, parts of the day and runs. A "Reviewed by / Approved by / Date" block closes the report. The impact report uses the same name. |
| R-2, R-3 | Report rewritten in plain words: "timer change", "smart timing", "traffic level: busy (67% of capacity)" instead of "load 0.67", no p-values in the main text, "too small to matter" instead of "small", and the engineering detail moved to a closing section. |
| R-4 | One instruction everywhere: run the new timing for at least a week, count every few minutes at the same hours, 5 counts minimum and 10 better. |
| T-1 | New page "How we tested this and what it cannot tell you" (linked from the home page and the sidebar). The file path was removed from the home page. |
| U-2 | Locked demo steps have a tooltip and a line saying each step unlocks when the one before is done. |
| U-3 | The error for a bad green time appears when you leave the box and says the round shown still uses the last good value. |
| U-4 | "Start over" gives truly blank rows. If the review step still has the untouched example numbers, a warning says so. |
| U-5 | Phone: the junction picture no longer overlaps; the three main links fit at 390 px. |
| U-6 | Skip link added. The "six h1" finding was a false alarm: five of the six are in hidden screens that are not exposed to a screen reader. |
| U-7, B-3 | All-zero "before" counts are rejected with a clear message. Error text now reads "no part of the day called 'Lunch'". |
| U-8, N-1, N-2 | Agent list shows what each was trained for instead of file names; training progress and result use plain words ("attempt 1 (best, kept)"); the command-line reference was removed. |
| A-1, A-2 | Toggle buttons expose `aria-pressed`; progress bars have `role="progressbar"` and a value; progress and status text are announced politely. |
| A-3 | Report tables have header scope and sit in a scroll box; the report no longer overflows at 390 px. Print rules keep rows and the sign-off block together. |
| N-3 | The progress text explains that the bar moves when a part of the day is finished and gives the time estimate. |
| N-4 | The cancel button says "Cancelling... this can take up to a minute". |
| N-5 | When every count was judged "different traffic", the headline says so. |

### Not changed (and why)

- **Login, roles, audit trail, Nepali language, spreadsheet import, junction portfolio, pedestrian modelling, other junction types:** these are product decisions, not defects; see section 7.
- **Cancel still takes 30-40 s:** the training job only checks for a cancel request between episodes. The page now says so.
- **Run times can exceed the estimate when the computer is busy:** the page now says so, but the estimate itself was not changed.
- **Quick runs are still labelled "preliminary"**, which is intended.

## Limits of this evaluation

- Not run: the default training job (120 episodes, 3 seeds, estimated 18 minutes); only 20 episodes with 1 seed, plus a cancel test.
- Not run: real Safari on macOS, Edge, a real phone, or a real screen reader. Firefox and WebKit were run through Playwright, and accessibility was checked from the accessibility tree and attributes only.
- Several run times were measured while other test jobs were using the machine, so they are worst-case figures.
- Everything was judged on simulated data. I cannot say whether the advice is right for any real junction.
- No login exists, so permission and security testing was out of scope. Path-traversal and bad-request responses were checked only briefly.
