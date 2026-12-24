---
name: job-search
description: Find open roles that fit the user, check each on the employer's own page for level, eligibility, sponsorship and pay, and record them in the tracker. Use for "find me jobs" and regular job scans. Never applies.
---

# Job search

Find openings, check them, record them and report back. **Read-only on the web:** never apply, fill in a form, create an account, message anyone or react to a post.

## Read first

If a file is missing, run `skills/setup/SKILL.md` first. If only an answer you need still says `[[ASK: ...]]`, ask for that one and save it.
- `shared/Preferences.md`, sections 3 and 4: what fits, sponsorship and pay
- `shared/Current_Plan.md`: which regions and employers come first
- `shared/Trackers.md`: where to record, how to spot duplicates, employers to skip
- `shared/Profile.md`: eligibility

## Settings

| Setting | Value |
|---|---|
| Look back | 24 hours for a daily run, 7 days for a first run. Still short? Widen to 30 days |
| Target per run | What the user asked for, or about 20 checked new roles. **Never pad** with poor matches |

## What fits

Use the user's roles, level, experience limit, languages and exclusions. Always leave out:
- roles that need a qualification, licence, clearance or citizenship they don't have
- roles that need a language they don't speak. "A plus" is fine; note it
- graduate programmes whose graduation dates exclude them
- internships that need current enrolment, if they aren't enrolled

## Where to look

**1. Company careers pages come first.** Use job boards to discover companies, then check each company's own page. If nothing fits, note "checked, no fitting role" so the next run doesn't repeat it.

**2. The job board script.** `scripts/job_board_feeds.py` checks about 140 employers' public boards in one go:

`python skills/job-search/scripts/job_board_feeds.py --output results.json`

It uses `shared/search_config.json`. Every result still needs the checks below. It needs open internet access, so run it on the user's computer if a cloud sandbox blocks it. The employers in `scripts/boards.json` are mostly tech companies: add ones that suit the user. The board name is in the link to any of their jobs, such as `boards.greenhouse.io/<board>`, `jobs.lever.co/<board>` or `jobs.ashbyhq.com/<board>`.

**3. Job sites.** Use the ones chosen in `Preferences.md`:

| Region or type | Sites |
|---|---|
| Everywhere | LinkedIn Jobs, Indeed, Glassdoor, Google's job search |
| UK and Ireland | Gradcracker, Bright Network, Prospects, TARGETjobs, IrishJobs |
| Europe | Relocate.me, Welcome to the Jungle, Arbeitnow, EURES, StepStone |
| Asia | Japan Dev, TokyoDev, GaijinPot, Cake, MyCareersFuture, JobsDB, Naukri |
| Australia and New Zealand | Seek, GradConnection, Prosple |
| Middle East and North Africa | Bayt, GulfTalent, Naukrigulf, Wuzzuf |
| North America | Handshake, Simplify, Dice, Job Bank (Canada) |
| Remote | We Work Remotely, Remote OK, Remotive, Himalayas, Working Nomads |
| Start-ups | Wellfound, Y Combinator's Work at a Startup, the monthly Hacker News "Who is hiring?" |

Also check job-alert emails from the last 7 days, if the user lets you read their mailbox.

**LinkedIn and other sites with limits:** use public pages, or a browser where the user is already signed in and has agreed to you using it. Never sign in for them. Go at a human pace, respect the site's terms, and stop if it shows a warning or a check.

## Check every role

Open the full posting on the employer's own site. Never decide from a search snippet or a saved copy.

**Still open?** Confirm it accepts applications. A talent pool isn't a vacancy. Give the real posting date or "unknown", never the date you found it.

**Sponsorship,** if the user needs it there:

| The posting | Record as | Then |
|---|---|---|
| Offers a visa, work permit or relocation support | **Offered** | Include |
| Says nothing about the right to work | **Not stated** | Follow `Preferences.md`, section 4 |
| Says no sponsorship, or asks for an existing right to work | **Refused** | Follow `Preferences.md`, section 4 |

Watch for the same in other languages, such as "kein Visa-Sponsoring" or "permis de travail requis". Some governments publish lists of employers licensed to sponsor, including the UK and the Netherlands. Check those, and rank an employer lower if it isn't listed.

**Pay.** It should clear the user's minimum and, if they need a visa, the visa's salary minimum. Look that up on the government's own site, not from memory, and save it in `Preferences.md` with the date. Check it again after three months or a new year.

**Remote roles.** All three must hold:
1. They can hire from the user's country, directly, by contract or through an employer of record. A matching time zone isn't enough.
2. The pay meets the user's minimum. If it isn't posted, say so.
3. The role and level fit.

**Leave out** unpaid work, pay-to-apply schemes, vague agencies, and anything that asks for money or ID up front.

## Record

Add one row per role to **Leads**, using the columns in `Trackers.md`.
- **Evidence:** the posting's own words on sponsorship, 15 words at most, or "not stated"
- **Status:** `New`. Leave **Claimed by** blank. Don't add roles the user has already applied to
- **Why:** one line, with notes such as "needs a reference" or "video interview"

| Fit | Meaning |
|---|---|
| **A** | Right level and skills, and no open question on eligibility, sponsorship or pay |
| **B** | Good match with one open question, such as sponsorship not stated |
| **C** | Weaker, but worth a look |

**Recruiters:** add people whose public posts announce a fitting role. Record an email only if they published it themselves.

## Report

- Totals: new leads by fit, and how many you left out and why
- **Top picks:** up to 10, each with company, role, city, sponsorship or pay, deadline and link
- **Closing within 7 days**
- What you couldn't check
- If nothing new turned up, say so in one line
