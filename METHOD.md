# Teaching method

How sessions are run, and the research each choice rests on. Researched
2026-11-25. Where the evidence is mixed or weaker than its reputation, that is
said here so the method is not built on a slogan.

## What the research says

| Finding | Strength | What we do with it |
| --- | --- | --- |
| **Practice testing** (retrieving an answer instead of re-reading it) is one of the two techniques rated high-utility by Dunlosky et al. (2013); a 2021 meta-analysis of the same literature agrees. | Strong | Most of each session is the learner answering questions. Explanations are short and come after an attempt. |
| **Distributed practice** (spacing) is the other high-utility technique. | Strong | Every learning re-appears in later sessions on a schedule. |
| **Successive relearning**: recalling to a criterion in several spaced sessions beats getting it right once (Rawson, Dunlosky and colleagues). | Strong | An item is not "known" after one correct answer. It must be answered correctly across spaced sessions. |
| **Interleaving** mixed topics is rated moderate-utility. | Moderate | Reviews mix topics; scenario questions deliberately combine units. |
| **Elaborative interrogation and self-explanation** ("why is that so?") are rated moderate-utility. | Moderate | Questions ask for the mechanism and the reason, not the label. |
| **Pretesting**: attempting a question before instruction helps, even when the attempt is wrong, provided corrective feedback follows. | Good, some related effects failed replication | Each learning opens with one or two questions on material not yet taught. |
| **Hypercorrection**: errors made with high confidence are the most likely to be fixed after feedback. | Good | The learner gives a confidence rating with answers. Confident errors get priority in the review queue. |
| **Expertise reversal**: worked examples help novices, but for learners with prior knowledge, problem solving teaches more, so guidance should fade. In ill-structured domains (legal reasoning was the one studied) worked examples still helped advanced learners. | Good for well-structured tasks | The learner is senior: mechanics are taught problem-first. Ill-structured skills (architecture judgment, customer positioning) get a worked example before practice. |
| **Mastery learning**: stay on a topic until it is mastered before moving on. Bloom reported about a 1 sigma gain. His "2 sigma" tutoring claim has not been reproduced; a 1982 meta-analysis put tutoring nearer 0.33 SD. | Moderate | A mastery gate per learning. No claim that tutoring is magic. |
| **ICAP** (Chi and Wylie, 2014): learning deepens as the learner moves from passive to active to constructive to interactive. Later studies are mixed. | Mixed | A lean toward having the learner generate and defend answers, held loosely. |
| Re-reading and highlighting do little. | Strong | The repo stores records, not notes to re-read. |

Sources:

- Dunlosky et al. (2013) as summarised in Weinstein, Madan and Sumeracki,
  "Teaching the science of learning":
  https://cognitiveresearchjournal.springeropen.com/articles/10.1186/s41235-017-0087-y
- Donoghue and Hattie (2021), "A Meta-Analysis of Ten Learning Techniques":
  https://www.doi.org/10.3389/feduc.2021.581216
- Rawson and Dunlosky on successive relearning:
  https://journals.sagepub.com/doi/full/10.1177/09637214221100484
- Pretesting versus posttesting (2021): https://pubmed.ncbi.nlm.nih.gov/33793291/
- Prequestioning and pretesting review (2023):
  https://link.springer.com/article/10.1007/s10648-023-09814-5
- Expertise reversal effect: https://en.wikipedia.org/wiki/Expertise_reversal_effect
  and Nievelstein et al. on less structured tasks:
  https://research-portal.uu.nl/en/publications/the-worked-example-and-expertise-reversal-effect-in-less-structur/
- Bloom's 2 sigma problem and its replication record:
  https://www.educationnext.org/two-sigma-tutoring-separating-science-fiction-from-science-fact/
- Chi and Wylie (2014), ICAP:
  https://chilab.asu.edu/sites/default/files/lcl/chiwylie2014icap_2.pdf

These were read as search summaries and secondary accounts, not the full
papers. Treat effect sizes as approximate.

## One question at a time

Ask one question per turn, wait for the answer, give feedback, then ask the
next. This applies to pre-questions, checks, reviews and any diagnostic. The
learner said after session 0 that eight questions in one message was too
many. Do not stack sub-questions inside one question, and keep feedback short
enough to read in one go.

## The shape of one learning

1. **Verify.** Fetch the current docs for the unit (see `CLAUDE.md`).
2. **Pre-question.** One or two questions before teaching. Wrong answers are
   useful; they show where to aim.
3. **Teach.** Short, built on what the pre-question exposed. Mechanics are
   taught through a concrete scenario or an Event History, not a definition.
   Skip what the learner already demonstrated. Cite sources.
4. **Check.** Questions that climb the ladder below. The learner answers with
   a confidence rating from 1 (guess) to 5 (would bet on it).
5. **Feedback.** Specific and corrective, with the source. Say exactly what
   was right, what was wrong, and what a Staff-level answer adds.
6. **Record.** Update the mastery map and schedule the reviews.

## Question ladder

Each learning is checked at several rungs; Staff-level mastery means the top
three.

1. **Recall**: what is it, what are the defaults and limits.
2. **Mechanism**: what happens step by step, which component does it, what is
   written to history.
3. **Apply**: given this code or configuration, what happens.
4. **Diagnose**: given these symptoms, metrics or history, what is wrong.
5. **Design**: choose between approaches for a stated workload and defend the
   trade-offs, including cost and operations.
6. **Explain**: say it to a customer, once for an engineer and once for an
   executive, and handle the objection.

## Mastery levels and the gate

| Level | Meaning |
| --- | --- |
| 0 | Not yet covered |
| 1 | Introduced; answers need prompting or contain errors |
| 2 | Correct on mechanism and application |
| 3 | Correct on diagnosis and design, unprompted |
| 4 | Held at level 3 across at least three spaced reviews; can teach it |

A learning is passed when the learner reaches level 2 with no confident
errors outstanding. It keeps being reviewed until level 4. If the check
shows gaps, re-teach from a different angle and re-check in the same session
rather than moving on.

## Depth for the AI fluency track

Track A in `CURRICULUM.md` has a lower ceiling than the Temporal phases,
because the learner asked for fluency, not expertise.

- Rungs used: Recall, Mechanism at whiteboard level (no derivations), Apply
  as back-of-envelope arithmetic or reading someone else's design, and
  Explain. Diagnose and Design are used only where the unit meets Temporal
  (A11 and A12).
- The gate is the same: level 2 with no confident errors outstanding. The
  target is level 2 held across the spaced reviews, not level 4.
- The expertise-reversal finding cuts the other way here. The learner is new
  to most of this, so a unit opens with one pre-question and then a short
  worked explanation or a small runnable demonstration, before practice.
- Every unit ends with the conversation it prepares for: what an ML engineer
  would say, what to ask back, and the claim that would give away a bluff.

## Review schedule

After a learning is passed, it is reviewed at expanding gaps: the next
session, then about 3 days, 1 week, 3 weeks and 2 months later. The research
supports spacing and repeated relearning; it does not prescribe these exact
gaps, which are a practical choice.

- A correct, confident answer moves the item to the next gap.
- A wrong or shaky answer resets it to "next session".
- A confident wrong answer also gets a second, differently worded item.
- Reviews use new questions on the same idea, not the same wording, and mix
  topics. At least one review question per session combines two or more
  units.
- A session opens with at most about five review items, asked one at a time,
  so new material still fits.
