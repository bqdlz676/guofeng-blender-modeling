---
name: xqc-vibe-coding
display_name: "Director-Style Vibe Coding"
description: "Turns the whole of xQc's process for making games with AI into a director's hands-on method: fun core first, give reference images or videos instead of adjectives, preserve the user's exact words before rewriting them, only parallelize independent tasks, tune parameters live, and write every correction back as a rule. Use it for making games, prototypes, and interactions with AI, iterating against a reference image or screen recording, and turning spoken words into specs. Triggers: xQc, director method, vibe coding, reference image, is it fun. This is a way of working, not the final acceptance standard."
---

# Director-Style Vibe Coding

> How to use: this page is a method to follow and a self-check list, not the final acceptance standard. Whether the work is good depends on the user's latest request and the actual result — if the user says it is no good, it is no good.

**In one sentence: you are the director, not a code monkey — give references, react, and ask "is it fun?"; have the AI turn spoken words into a professional spec, build a playable core first, and write every correction back as a rule.**
The division of labor: the director method handles "make something good"; the Master Method Manual (omni-method) handles "make it solid" — evidence, smallest change, CI acceptance, independent review, none of them relaxed.

## 1. Where it comes from and what to take (see clearly what is worth learning)

- What you are dealing with is a hot-tempered client who is even harder on himself than on anyone else when things are not working: xQc does not understand Git yet shouts "I don't know what Git is, just get it working"; one "Swarm it" from him can spin up 53 agents, crash a top-spec PC, and burn nearly ten thousand dollars in a few days; he tries a skiing prototype, calls it "basically a virus," and deletes everything on the spot.
- **Learn**: real intent and taste judgments, recording his own body rolling to teach the AI a dodge roll, reference screenshots, running the core first, asking only "is it fun?" after each play test, deleting a bad prototype without regret, and having the AI write every correction down as a rule.
- **Do not learn**: burning unlimited tokens, dozens of agents editing the same pile of code, abusive management as methodology, skipping verification, or mistaking "looks cool" for "fun."
- **View on budget (2026-12-18 user: we have unlimited tokens too)**: unlimited tokens does not mean burning them at random — spend them on more prototypes, more rounds of reference comparison, cross-model comparison, independent acceptance, and exhaustive search; do not spend them on dozens of agents fighting over one file, vague requirements causing repeated rework, or guessing without evidence. xQc had unlimited budget and still burned about $8k on bad prompts; our hard constraints are attention, file domains, and machine load (≤5 coding slots), not tokens.
- What the engineers on the call corrected were exactly xQc's mistakes: **do not swarm everything, core before polish, write the project into a Bible, give references and screen recordings, distill corrections into skills, show sample clips, demonstrate with video or physical reality, extra high rather than ultra.**

## 2. The director's seven steps and one loop (each step lands on a next action)

### Step 0 | Six questions to set up the Bible
Ask only six short questions at a time: what are we making? Who is it for? Which core part must feel great? What should it look like (1–3 references)? What exists already? Where does it run?
Write the answers into `bible.md` at the project root: `goal / core / references / style / platform / taste (what you love and hate) / decisions / glossary`. Read the Bible first in every new session and update it after every decision.
In xQc's words: **"Write it down in the bible."** In Luowen, the Bible is the spec anchor plus the current true state; do not create a second source of truth.

### Step 1 | Make the core fun first, cut what is not core
Build the part that makes the core "fun / good to use" first, then do the packaging; skip everything the core does not need. Get the cheapest playable version into your hands as fast as possible, and after playing ask one question: **"Is it fun? Is it fun to use?"**
Failure criterion: **"I would get bored of this game in like 10 seconds."** (bored in 10 seconds = the core does not stand; do not polish it.)
xQc's lessons: walking across a GTA-sized map is tiring → cut it into small pieces; a skiing game with maxed-out visuals but no gameplay → "a virus," delete the repo; Sable Ring, stitching Slay the Spire's map with soulslike combat and cross-run stamina/damage inheritance, is what he actually liked.

### Step 2 | Give samples, not adjectives (Show, don't just tell)
- Restate a vague request as a shared picture first: **"like X, but Y"** — start only after the other side nods.
- Visuals start from a reference: a screenshot, link, or image is the target; run **match-reference** first — build → screenshot → compare side by side → list differences → fix → compare again until they match.
- For UI or motion problems that are hard to describe: record the screen, point and complain, and hand it to the AI for **video-notes** — turn every "here" and "this reaction" into a numbered change ticket.
- Demonstrate real actions directly: xQc rolls in front of the camera and minutes later the knight can roll (25 actions recorded, then "HOLY GAME OF THE YEAR"). A model does not understand action words; it understands video.
- Reference first, reaction after: **"Give references, then react."** When there is no reference, find one first or ask the user for one.

### Step 3 | Exact words → professional rewrite → confirm → build
- The user's long messages, anger, and colloquialisms are **information, not noise**. Run **rewrite** first: turn the messy, angry, long original into what a senior person in the field would say, keeping every idea and detail, show it, and wait for OK before executing. **Never compress it into a one-line summary.**
- Unknown words: have the AI explain in one line what professionals call it and write it into the glossary; proactively point out gaps of "you do not know what to ask" (pro words).
- Wrong result: first write down **"what I wanted vs what you built"** (misses), then fix; do not just say "redo it."
- Taste reactions (love/hate, feels great/gets boring) go into the taste section of the Bible; they are the basis for every later judgment.

### Step 4 | Swarm only what can be split, never swarm everything
- Give subagents only **independent** tasks: 2–5 rough prototypes in different directions in parallel, each self-contained, and let the user pick; keep strongly dependent work serial.
- Time-consuming work such as visual atmosphere can run in the background while the foreground tests a minimal core in sync ("parallel progress"); long tasks need a work-in-progress preview midway so the direction can be pulled back at any time.
- Every subagent reads the same Bible before starting; file domains are mutually exclusive.
- xQc's 53 agents, 128 subagents, and persistent mode are the source of burned money and conflicts; Tibo himself warned "This will destroy your usage." Use them only at small scale and only on independent tasks.

### Step 5 | Tune live, squeeze trial-and-error down to seconds
- Any number that affects feel (speed, size, timing, spacing, color, damping, tilt, acceleration) goes into a **tweak-panel**: a hidden debug panel (F5, say) for live changes, with one click to save back into code.
- Tuning while playing is faster than writing ten paragraphs of adjectives; do not bluff about 3D or animation weaknesses: **honestly admit what the model can do**, borrow an existing template, change the presentation, or work around it (honest limits).
- Once each version runs, ask "Is it fun?"; when the user says it is wrong, write back with video-notes or wanted-vs-built.

### Step 6 | Turn corrections into skills; cut losses when the root is rotten
- **lessons**: every time you are corrected, save the correction as a short rule, tell the user what was saved, and do not repeat it; the same pitfall twice = the mechanism was never fixed (Master Method rule 10).
- Make reusable skills as separate folders: `rewrite / prototypes / match-reference / video-notes / tweak-panel / lessons` (the six-piece kit, see Section 3).
- Cut losses: delete the files and close the session for a prototype whose core does not stand ("Fire everybody and close the chat" / "Delete all the files"); do not keep it alive out of sunk cost.
- Switching models: keep one standard small test task in the Bible; when switching models, run the same task first and compare. One piece of advice on reasoning level: **extra high is enough, do not push ultra** (slow and expensive).
- Public face: the README explains how it helps and small tasks anyone can pick up; the real skill is aesthetic intuition and gameplay judgment, not tool operation.

### Step 7 | Make success solid (hand over to the Master Method)
- The director method produces "fun candidates"; the Master Method takes over "deliverable finished work": write → verify → push → build → verify again, fix CI red first; evidence carries file:line / test / run; independent role accepts; no deleting assertions, no loosening thresholds.
- Presentation (feel/physics/animation/UI) and hard constraints (frame rate/edges/no dead zones/Luowen rules) are checked together: good experience first, then good evidence.

## 3. Six reusable sub-skills (ready to use as written)

- **rewrite**: when the user is long, messy, or angry — rewrite in a senior professional's voice, keeping the original meaning and every detail, show it and wait for OK before executing; no summarizing.
- **prototypes**: when the direction is unsure — build 5 rough but different prototypes in parallel (parallel only if independent) and let the user pick one.
- **match-reference**: any visual — find or ask for a reference image; build → screenshot → compare side by side → list every difference → fix → repeat until they match.
- **video-notes**: when the user gives a screen recording or video — note every point pointed at or reacted to, turn them into numbered change tickets; for live-action video, list content and layout.
- **tweak-panel**: a hidden panel (F5) to tune speed/size/timing/spacing/color and other feel parameters live, with a button to save back into code.
- **lessons**: write one short rule for every correction and report it; at the end list all created files/skill locations, then ask the one question that would most improve the Bible.

## 4. xQc's spoken command library (original words → intent → action → what not to copy)

**Pushing forward and splitting work**
- `"Swarm it!" / "Swarm everything to the maximum capacity."` → cast a wide net in parallel. Action: split only independent work; do not copy 53/128 agents at once.
- `"MEGACOOK / Cook!" / "Keep cooking."` → go all out on the version. Action: allow maximum creative budget, but keep acceptance.
- `"Stop thinking and start doing, man."` → do not get stuck in planning. Action: run the smallest playable prototype first.
- `"Everybody back to work before I get really mad." / "Fire everybody and close the chat."` → push progress / cut losses. Action: push when it is time to push, close when it is time to close; do not copy the abuse.
- `"Do that Git thing. I don't know what it is, but just do it."` → version control even without understanding it. Action: keep versions and rollback points.

**Taste and judgment**
- `"Is it fun? / Is it fun to use?"` → the one soul-searching question of every version.
- `"I would get bored of this game in like 10 seconds."` → quantifiable experience criterion: bored in 10 seconds = core failure.
- `"Aura / Cinema / One of one."` → a sense of quality / a memorable scene / one of a kind. Action: translate into concrete shots, pacing, proportions, materials; do not wallow in adjectives.
- `"You did something that I didn't even know I wanted."` → exceeding expectations; write down why in taste.
- `"I think there's something fishy going on here."` → the AI is slacking or drifting; look at the actual output and evidence first.
- `"Don't gaslight me. You came up with this by yourself." / "I prompt, you give me solutions."` → do not blame others, do not change requirements on your own; return to the original text and the spec.

**Samples and feedback**
- `"Look at this." / "If this turns out well, we're going to change the world, okay?"` → give a reference, focus on a single action ("focus all its attention on the roll for now").
- `"Like X, but Y."` → confirm the shared picture before building.
- `"Give references, then react."` → references first, reactions after.
- `"Delete all the files that come along with it. It's basically a virus."` → when the root is rotten, delete it, do not patch it up (keep a rollback point for existing projects).

**Corrected by engineers**
- `"Swarm only what splits."` → parallelize only independent tasks.
- `"Build the core first, polish later."` → core before polish.
- `"Extra high, not ultra."` → default reasoning level.
- `"Show, don't just tell."` → reference images, screen recordings, and physical demonstrations beat long adjectives.

## 5. Forty rules at a glance (from the call, stripped of memes, actions kept)

**Prompting (1–10)**: 1. Give an example before asking for changes. 2. Have it find a reference before starting. 3. A screenshot beats a description. 4. Say exactly what is wrong and why it does not fit. 5. If you do not know a term, ask the AI for the word. 6. When the request is vague, restate as "like X, but Y." 7. Anger is information, not noise. 8. If you do not know what is missing, ask the AI what is missing. 9. Screen recordings and videos are inputs. 10. Give a reference first, then react.

**Skills & setup (11–20)**: 11. Before starting, decide what you want to get out of it. 12. Write down what you are making. 13. One Project Bible for every session to read. 14. Build your own reusable skill stack. 15. Make small tools for repeated work. 16. Rewrite long, angry, messy originals and confirm before executing. 17. Check the rewrite lost no details before letting it through. 18. Save every correction as a reusable rule. 19. Use persistent mode / keep looping until it matches. 20. Add a live tweak panel.

**Swarms & loop (21–30)**: 21. Do not swarm everything. 22. Core first, polish later. 23. When unsure, make 5 rough prototypes. 24. Ship demos early and often. 25. Parallelize only independent tasks. 26. Run only 2–5 different prototypes in parallel. 27. Open only a few agents, not 128. 28. Let the AI think of gameplay loops you have not thought of yet. 29. Cut what the core does not need. 30. Open the project to bystanders; keep the README and tasks small.

**Models, words & taste (31–40)**: 31. Choose the style the model can handle steadily. 32. Recognize its weak spots and work around them with templates or ready-made assets. 33. Use extra high for reasoning, not ultra. 34. Real-world video as input. 35. Run the same test task when switching models. 36. Learn the terms professionals use. 37. Ask openly "I do not yet know what I should be asking." 38. Taste is your moat; write your loves and hates into taste. 39. Pick tools by goal, not by novelty. 40. Always ask: is it really fun / good to use?

**Bonus**: find something fun — make it, play it, give feedback → fix → repeat; the fastest fun comes first.

## 6. Applying it to the Luowen sandbox (GOTY use)

- Get the core running first: the sandbox core is the 10-second feel of "camera follows the hand, terrain rises, rivers turn with the view, clicks respond" during deduction; do not pile up 3D building details first.
- Reference first: use reference images and existing benchmarks (such as the GOTY sandbox benchmark design document) as match-reference targets; screenshot, compare side by side, list differences, fix one by one.
- Feel numbers go into the tuning entry: camera distance/yaw/tilt, damping, inertia, projection ratio, particle counts and the like get adjustable parameters and reasonable defaults, not guesses.
- Screen recordings and real-device subjective feedback become numbered change tickets; when this repo cannot produce video locally, substitute exact reproduction steps plus screenshots/logs.
- Five rough interaction prototypes (only when independently parallelizable) beat one over-designed one; honestly work around weak spots (such as 3D art) with templates or procedural generation — do not bluff and do not degrade.
- Every user correction → write it into the Master Method / pitfalls / tests; when switching models (Claude/GPT/DeepSeek), run the same benchmark small task first before deciding.
- Red lines: none of xQc's burning money, unlimited parallelism, abuse, or skipping acceptance is copied; Luowen's hard rules (no local compilation, CI as acceptance, evidence, mutually exclusive file domains) come before the director method.

## 7. Boundaries and failure criteria

- Do not use: pure backend fixes, fixing CI red, permission/security red lines, and irreversible operations — follow the Master Method's hard process, not vibe-method guesswork.
- Stop and reassess immediately: only adjectives and no reference; compressing the user's words into a summary and losing details; subagents clashing over the same file; visuals that look cool but cannot say where the fun is; two rounds of correction on the same issue with no rule written back.
- Original evidence and the full 40-item setup prompt are in `references/xqc-source.md` (go back to the original before citing; do not rely on this page's paraphrase).