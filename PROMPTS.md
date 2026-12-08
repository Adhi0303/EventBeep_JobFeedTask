# AI prompts used

Tool: Claude Code (Anthropic), in this repo. Prompts are listed in order, as typed (spelling unchanged).
General questions about setting up Claude Code itself are left out because they aren't about this task.

1. **Understand the repo**
   > ok understand clearly about whole project repo job feed starter and this is about and what we have to do it in here. the things they asekd to do the given task and the add ons that we can build it in like how we can enhance it

2. **Project instructions file**
   > /init (Claude Code's built-in command: analyze the codebase and create CLAUDE.md)

3. **Problem analysis, no code changes**
   > Read PROJECT_GUIDE.md, ISSUE.md, jobfeed/feed.py, tests/test_feed.py, and inspect data/jobs.json.
   > Do NOT edit any code yet, and do NOT pick or build the Backend or Frontend track yet.Fill in MODULES.md with 3 priority-ordered sections:
   > 1. Known Problems & Constraints (P0): Every bug and rule from ISSUE.md and tests/test_feed.py, plus constraints we must preserve for hidden tests.2. Hidden Issues & Edge Cases (P1): Analyze jobfeed/feed.py and data/jobs.json like an engineer to uncover any hidden bugs, data quirks, or edge cases not mentioned in ISSUE.md that hidden tests or reviewers might check.3. Smart Extras (P2): Small, high-value additions that make this internship task stand out without over-engineering.Keep MODULES.md clear and concise. After creating it, stop and give me a simple step-by-step workflow to fix them one by one.

4. **Step 1: baseline**
   > Start with Step 1. Install pytest if it's missing, run the baseline tests to confirm the 3 failures, and create PROMPTS.md with the prompts we've used so far.

5. **Housekeeping + Step 2: fix normalize_city**
   > Yes. Add PROJECT_GUIDE.md, __pycache__/, and .pytest_cache/ to .gitignore, revert the accidental blank line at line 1 of jobfeed/feed.py, and commit CLAUDE.md, MODULES.md, PROMPTS.md, and .gitignore.
   >
   > Then proceed directly to Step 2 (fix normalize_city, verify 1 test passes, and commit).   the git is already initialized to this folder

6. **Push to GitHub**
   > https://github.com/Adhi0303/EventBeep_JobFeedTask.git  push the current codebase to the repo and after every main fixes in the code push to the repo

7. **Steps 3-7**
   > Go ahead and run Steps 3 through 7 one by one in order. Keep each step as its own commit and push to main, append this prompt to PROMPTS.md, never edit tests/test_feed.py, and stop right before Step 8 so I can choose between Backend and Frontend.
