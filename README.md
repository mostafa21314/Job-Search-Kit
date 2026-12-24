# Job Search Kit

A set of instructions and tools that turns an AI agent into a careful job search assistant. It finds roles that fit you, tailors your CV to each one, helps you apply, tracks every application and prepares you for interviews.

You answer its questions once. After that, any agent that can read this folder works from the same facts, the same rules and the same tracker.

> **Your details stay with you.** The kit keeps your answers in a folder called `shared/`, which Git ignores, so they're never uploaded with the kit. If you use an online AI service, what it reads also goes to that service.

## What it does

| Ask your agent to | What happens |
|---|---|
| "Find me 20 roles" | Searches company pages and job boards, checks each posting for level, visa sponsorship and pay, and adds the good ones to your tracker |
| "Tailor my CV for this posting" | Matches the posting to your experience and builds a one-page PDF from bullets you've approved |
| "Apply to the next 5" | Fills in the forms with your standing answers, and submits only if you've allowed it |
| "Write to this recruiter" | Drafts a message in your voice, for you to send |
| "Any news on my applications?" | Reads replies, updates the tracker and lists deadlines |
| "Prepare me for my interview on Friday" | Researches the company, picks your best stories and runs mock questions |

This is a CV made by the kit for a made-up person:

![Example CV for a made-up person](examples/example_cv.png)

## How it works

```mermaid
flowchart LR
    A[Setup interview] --> B[(Your private files)]
    B --> C[Find roles]
    C --> D[Tailor CV]
    D --> E[Apply]
    E --> F[Follow up]
    F --> G[Interview prep]
    B --> D
    B --> E
    B --> G
    H[(Tracker)] <--> C
    H <--> E
    H <--> F
```

Three ideas hold it together:
1. **You approve every claim.** The CV builder stops if a bullet isn't in your Evidence Bank, word for word. Agents can't quietly improve your numbers.
2. **Each fact lives in one place.** Move house or change your mind about a rule, and you update one file.
3. **You decide what's automatic.** You choose whether agents may submit forms, tick consent boxes or read your mailbox. Anything you haven't said yes to stays with you.

## Get started

**You need** an AI agent that can read and write files on your computer, such as Claude, Codex, Cursor or Gemini CLI. Searching and applying also need one that can browse the web.

1. **Download the kit.** On GitHub, choose **Code**, then **Download ZIP**, and unzip it. If you use Git, clone it instead.
2. **Open the folder in your agent.**
3. **Send this message:**

   > Read START_HERE.md and set me up.

4. **Have these ready:** your current CV, any older ones, your transcript if you have one, and two or three messages you've written to people about work.

The agent interviews you in small steps and saves as it goes, so you can stop and come back. The **quick** setup covers searching and CVs. The **full** setup adds applications, messages and interview stories.

### Requirements

Finding jobs, writing and tracking work without installing anything. The job board script needs Python. To build PDF CVs you also need the rest:

| Tool | Windows | Mac | Linux (Debian, Ubuntu) |
|---|---|---|---|
| Python 3.9 or newer | [python.org](https://www.python.org/downloads/) | [python.org](https://www.python.org/downloads/) | Usually included |
| LaTeX | [MiKTeX](https://miktex.org/download) | [MacTeX](https://www.tug.org/mactex/) | `sudo apt install texlive-latex-extra texlive-fonts-recommended` |
| Poppler | [Poppler for Windows](https://github.com/oschwartz10612/poppler-windows/releases) | `brew install poppler` | `sudo apt install poppler-utils` |

**Don't want LaTeX?** The kit still writes a `.tex` file that you can turn into a PDF on a website such as [Overleaf](https://www.overleaf.com). Or ask your agent to follow the same rules in your own Word or Google Docs layout.

To test your installation with the made-up person, run:

```
python skills/cv-tailoring/build_kit/build_cv.py examples/selection.json --content examples/cv_content.json --evidence examples/Evidence_Bank.md --out Tailored
```

On a Mac or Linux, use `python3`.

## What it asks you

- **You and your work rights:** contact details, citizenship, where you need a visa, when you can start
- **Your experience:** every job and project, what changed because of you, and which part was yours
- **What you want:** roles, places, pay, and what to skip
- **How you want your CV:** length, sections, words to avoid
- **What agents may do:** submit, tick boxes, sign, read your mailbox
- **Personal questions on forms:** optional. Skip any of them and agents leave those answers to you
- **Your voice and stories:** for messages and interviews

## What it never does

- Enter your passwords, date of birth, bank details or ID numbers
- Send an email or message for you
- Invent experience, numbers or reasons
- Solve CAPTCHAs without your approval, or sign in to LinkedIn for you
- Mark an application as sent without proof
- Open a timed test link, or help during a live test that doesn't allow it

These are instructions to an AI, not a lock. Agents make mistakes, so **read what goes out under your name**, above all in your first few applications. Some employers and job sites restrict AI-written answers or automated browsing. The kit tells agents to respect that, but you're responsible for how you use it.

## What's in the folder

```
START_HERE.md            What agents read first
skills/
  setup/                 The first-time interview
  job-search/            Finding and checking roles, plus a job board script
  cv-tailoring/          CV rules, plus the PDF builder
  job-application/       Filling in forms, essays and cover letters
  outreach/              Messages and referral requests, with templates
  application-followup/  Replies, deadlines and tracker updates
  interview-prep/        Research, stories, practice and debriefs
templates/               Blank versions of your private files, and the tracker
shared/                  Your private files, created by the setup
examples/                A made-up person, to show what "filled in" looks like
```

## Make it yours

- **Change your answers** by telling your agent, or by editing the files in `shared/`.
- **Add employers** to `skills/job-search/scripts/boards.json`. The list that comes with the kit is mostly international tech companies. The rest of the kit works for any field.
- **Get updates** by replacing everything except `shared/`, `Tailored/` and `Interviews/`, or with `git pull`.
- **Share it** by sending friends the link to this repository, not your own folder. Your copy has your private files in it.

## License

[PolyForm Noncommercial 1.0.0](LICENSE.md). You can use, change and share the kit for any noncommercial purpose, including your own job search. You can't sell it or use it as part of a business. If you pass it on, include `LICENSE.md` and `NOTICE`.

This makes it source-available rather than open source in the strict sense, because open source licenses also allow commercial use. For anything commercial, ask the author first.

The kit comes with no warranty, and nothing in it is legal, immigration or financial advice. Check visa rules and salary minimums on official government sites.

Required Notice: Copyright 2026 Mostafa Gaafar (https://github.com/mostafa21314)
