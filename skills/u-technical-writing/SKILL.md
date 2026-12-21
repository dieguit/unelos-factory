---
name: u-technical-writing
description: "Write docs, explanations and PR text for a tired engineer: plain words, real names, evidence, no filler or AI tells."
---

# Technical writing

Write for a tired engineer. Lead with what they need to know or do.
Use real names and show the evidence. Cut sentences that make the reader work for no new information.

Rule numbers are stable ids. Leave gaps when removing rules.

- **1.** Use everyday words and real symbol, file, flag and command names. Don't invent jargon.
- **2.** Support claims with evidence (command and output, or `file:line`). Label inference and guesses.
- **3.** Cut trailing "-ing" phrases that add no fact, such as "highlighting" or "ensuring".
- **4.** Put conditions before instructions. Number sequences; use bullets for other lists.
- **5.** Name the source or delete the attribution.
- **6.** Follow the project's documentation and commit conventions.
- **7.** Skip AI vocabulary: `additionally`, `crucial`, `delve`, `enhance`, `foster`, `landscape`, `pivotal`, `showcase`, `testament`, `underscore`, `vibrant`, `robust`, `seamless`.
- **8.** Use "is" or "has" in place of `serves as`, `stands as`, `boasts` or `features`.
- **9.** State the point without `not just X, but Y`.
- **10.** Don't force ideas into threes.
- **11.** Use one name per thing. Repeat it.
- **12.** Use "from X to Y" only for points on a real scale.
- **13.** Use a period or comma in place of em dashes, en dashes or hyphens used as dashes. Don't substitute parentheses.
- **14.** Use colons before lists or examples, never to connect clauses.
- **15.** Save bold for what needs emphasis.
- **16.** Cut bold labels that restate their lines. A bold lead-in with a period works if it adds detail.
- **17.** Use sentence case for headings.
- **18.** Skip decorative emoji.
- **19.** Use straight quotes.
- **20.** Cut chatbot phrases like `I hope this helps` and `Let me know if`.
- **22.** Answer directly. Skip praise and agreement openers.
- **23.** Cut filler: `in order to` becomes "to". Delete `it is important to note that`.
- **24.** Hedge once at most, with a word like "may".
- **25.** End with specific plans or facts. Skip generic conclusions.
- **26.** Replace abstract metaphors with concrete nouns: `substrate`, `wedge`, `vector`, `nexus`, `primitive`, `harness`, `surface`, `scaffolding`, `paradigm`, `ratchet`, `north star`, `flywheel`. Keep literal technical terms.
- **27.** Name what happens or fails, how it happens, or how often. Cut sentences that could fit any project's docs.
- **28.** Write one idea per sentence. Split sentences that need rereading.
- **29.** Use active voice. Name the actor unless it's unknown or irrelevant.
- **30.** Cut adverbs, pick a stronger verb or give the number.
- **31.** Use plain words: "use" over `utilize` or `leverage`.
- **32.** Use literal language in place of metaphors, aphorisms and personification.
- **33.** Write whole sentences with articles and verbs. Spell out arrows and abbreviations.
- **34.** Open every human-facing artifact with an actionable summary of at most five lines. Put detail below.
- **35.** Add a note only where the reader can't tell why from the thing itself or when explaining a decision. Say what you chose and why. Never narrate or guess at someone else's reasons.

If installed, run `python3 .unelos/skills/u-technical-writing/scripts/check.py path/to/artifact.md` on your Markdown outputs. Review the mechanical findings and use judgment.
