---
name: job-kit-setup
description: Set up the Job Search Kit for a new user by interviewing them and filling in their private files, or update details they want to change. Use the first time the kit is opened, or whenever a required answer is missing.
---

# First-time setup

Interview the user, then write their answers into `shared/`. When you finish, every other skill works without asking for the basics again.

## Before you start

1. Tell the user, in a few lines:
   - what you'll ask about, and that they can stop at any point and carry on later
   - that answers are saved in `shared/` on their computer and Git ignores that folder. If they use an online AI service, what they type also goes to that service
   - that they can skip any personal question
   - **not** to send passwords, their date of birth, ID numbers or bank details
2. Create the files with `python skills/setup/setup.py` (or `python3`). It copies the blanks from `templates/` and never overwrites anything. If you can't run it, copy them yourself.
3. Ask which they'd like:

| Choice | Covers | Ready for |
|---|---|---|
| **Quick** | Parts 1 to 6 of `questions.md` | Finding roles and tailoring CVs |
| **Full** | All ten parts | Everything, including applications, messages and interviews |

## How to ask

- **Start with their CV.** Ask for their newest CV, any older versions, a transcript and their LinkedIn or portfolio text. Fill in what you can, show it, and ask only about what's missing or unclear.
- Follow `questions.md` in order. **Ask up to 5 related questions at a time,** and offer choices where it lists them.
- Save after every part, so nothing is lost if they stop.
- Replace each `[[ASK: ...]]` or `[[OPTIONAL: ...]]` with the answer. If they skip an optional one, write "Not given: ask me if a form needs it".
- **Don't guess.** If two documents disagree on a date, grade or number, ask which is right.
- If they say "whatever you think", use the suggestion in `questions.md` and tell them what you picked.

## Turning their experience into bullets

This is the most valuable part, so give it the most care. For each job and project, ask:
1. What did you build, change or run?
2. What got better, for whom, and by how much? How was it measured?
3. Which part did **you** do, and which was the team's?
4. Which tools or methods did you use?

Then draft 2 to 4 bullets for each job and 1 to 3 for each project, following the bullet rules in `skills/cv-tailoring/SKILL.md`. Show them and ask for approval one by one.

- **Approved:** write it between the APPROVED markers in `Evidence_Bank.md`, and the same words in `cv_content.json`.
- **Missing a number, or their part isn't clear:** put it under "Ask me before using" with the open question in bold.
- **No number exists:** help them find an honest one, such as a count, a time or the number of users. If there isn't one, write the bullet without it. Never estimate for them.
- **They couldn't talk about it for two minutes:** suggest leaving it out.

## Finish

1. Run `python skills/setup/setup.py --check` and ask whatever is still missing.
2. **Build a test CV** with everything they approved (see `skills/cv-tailoring/SKILL.md`). Show it to them and fix what they don't like. If LaTeX isn't installed, help them install it or explain the alternative in `README.md`.
3. **Open the tracker** and check you can read and write to it.
4. Show a one-page summary of the choices that matter most: roles, regions, sponsorship, salary, what you may do without asking, and how to answer personal questions. Ask them to correct anything.
5. Suggest a first step: "Find me 10 roles", or "Tailor my CV for this posting".

## Changing something later

When the user says something like "I moved" or "stop using that bullet", update the one file it belongs in, add the date, and say what you changed. Don't run the whole interview again.
