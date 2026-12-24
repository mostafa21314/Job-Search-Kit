---
name: cv-tailoring
description: Tailor the user's CV to a job posting using only bullets they've approved, then build, check, save and log it. Use for any new or edited CV, including every CV that goes with an application.
---

# CV tailoring

**Every CV follows this skill.** If you can't open the files below, stop and say so. Never tailor from memory.

## Read first

If a file is missing, run `skills/setup/SKILL.md` first. If only an answer you need still says `[[ASK: ...]]`, ask for that one and save it.
- `shared/Evidence_Bank.md`: every bullet, project, skill and award you may use
- `shared/cv_content.json`: the same content in the form the builder reads
- `shared/Preferences.md`, section 5: length, order and style
- `shared/Profile.md`: eligibility
- `shared/CV_Log.md`: search it for the company and role type

## Steps

1. **Read the real posting** on the employer's own page. Note the title, team, city, eligibility, responsibilities, must-haves, nice-to-haves and every named tool.
2. **Check eligibility.** Flag before building: citizenship, clearance, enrolment, degree level, years of experience, language, or no sponsorship. If the user asked for this CV themselves, build it anyway but tell them.
3. **Check for an existing CV** in `CV_Log.md` and the CV folder, so you don't build the same one twice.
4. **Match requirements to evidence.** List each requirement with the user's strongest evidence from the whole Evidence Bank, not just the last CV. Before calling something a gap, check the "Ask me before using" section too.
5. **Choose.** Keep the bullets and projects that cover the most important requirements and drop those that cover none. Put the best match first in each entry. Order each skills line to match the posting.
6. **Build**, **check**, **save** and **log**, as below.

Tailoring means choosing content from the posting's requirements. Reordering an old CV isn't enough. If yours ends up with the same content, be able to say why.

## Bullet rules

1. **One result, one number, one action:** "Accomplished X, as measured by Y, by doing Z." No second number, no list of features.
2. **Specific, but clear to a non-specialist.** Name the real method without stacking jargon.
3. **One line if possible, two at most.**
4. Vary the opening verbs.
5. Use the approved wording as it is. A new or changed bullet needs the user's OK on the number and on their own part before you use it.
6. Copy numbers exactly. Don't round, add "about" or change what a number measures.
7. Don't say the same achievement twice.
8. Team work must read as team work. Say "co-built" or "in a team of 4" where it applies.

**Never use** anything in the Evidence Bank's "Never list" or "Don't use" sections, even if an old CV has it.

## Build

Needs Python 3, LaTeX and Poppler (see Requirements in `README.md`).

1. Copy `examples/selection.json` to a scratch folder and change it for this role. It lists, by key, what goes on this CV:
   - `name`: `<Name>_<Company>_<Role>_<City>`, with no spaces
   - `sections`: the order they appear in
   - `skills`: each heading and its line, in the order you want
   - `experience`, `projects`, `leadership`: pairs of an entry's key and its bullet keys, such as `["harbourline", ["dispatch", "reports"]]`
   - `education`, `awards`, `publications`: keys
   - `max_pages`: 1 unless the user prefers more
2. Run:

   `python skills/cv-tailoring/build_kit/build_cv.py <selection file> --out <CV folder>`

It stops if a bullet isn't approved word for word. It also reports extra pages, text past the margin, and bullets that leave a word or two on a new line. Fix those by choosing different content, or by tightening the wording with the user's OK, never by changing facts.

**No LaTeX?** The builder still saves the .tex file, which the user can turn into a PDF on a LaTeX website. If they'd rather use their own Word or Google Docs layout, follow every rule here and edit a copy of that file instead.

## Check every CV

- [ ] The builder reports no problems
- [ ] Email, phone, links and dates are right
- [ ] Every skill is in the Evidence Bank
- [ ] You've looked at the page as an image

## Save and log

- Save in the CV folder from `Preferences.md`, in a subfolder for the month, such as `Tailored/2027-01/`. Never overwrite another role's file.
- Add one line to `shared/CV_Log.md`.

## Deliver

- **The user asked for the CV:** send the PDF with any eligibility flags, a short table of requirements and evidence, and the gaps.
- **It's part of an application batch:** no separate message. The batch report covers it.
