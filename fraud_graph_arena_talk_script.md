# The Graph Is Guilty

## Speaker script for PyData Global 2026

**Talk length:** 30 minutes  
**Language:** English  
**Format:** HTML notebook presentation  
**Speaker:** Ángel Álvarez Pascua

This script is written to be spoken, not read silently. The slide text carries the structure. These notes carry the explanation, the transitions and the jokes that should land without turning the talk into a stand-up routine wearing a data badge.

## The central idea

Fraud Graph Arena is a playable experiment about investigating synthetic fraud cases. The player must make decisions with incomplete information. The system must preserve the meaning of those decisions.

The technical story is therefore larger than the graph. It includes state, evidence, provenance, budgets, provider boundaries, protected truth, evaluation and tests. The dog is the visual guide. The architecture is the actual suspect.

## Delivery notes

- Keep the pace calm during the first ten minutes. The audience needs the game vocabulary before the architecture becomes useful.
- When a diagram appears, explain the relationship between its parts. Do not read every label as if it were a railway timetable.
- Make the distinction between a lead, an identity observation and a verdict several times. It is the ethical and technical spine of the talk.
- In the demo, narrate authority and cost as you click. The audience should understand who decided what, not just watch a graph move.
- If time is short, shorten Slides 8, 11 and 15. Keep Slides 2, 3, 6, 9, 10, 13 and 17 intact.
- Use the small **Case question** on each slide as a handrail. Answer it in the first sentence or use it to frame the transition; do not read it as a slogan every time.
- Aim the cheeky humour at our shortcuts, labels and overconfident software. The people affected by fraud are not the punchline.

## Timing spine

The deck is intentionally paced as a case, not as eighteen unrelated technical slides:

| Act | Slides | Time | Job |
|---|---:|---:|---|
| Open the case | 1–4 | 00:00–06:00 | Make the player, the loop and the evidence vocabulary clear. |
| Explain the origin and authority | 5–8 | 06:00–12:15 | Show why the experiment exists and where decisions live. |
| Invite the specialists | 9–12 | 12:15–20:15 | Explain Zingg, GraphFrames, bounded interaction and the ledger. |
| Prove the laboratory | 13–16 | 20:15–25:00 | Separate truth from evaluation, then turn failures into practices. |
| Run and release the case | 17–18 | 25:00–30:00 | Demonstrate one honest journey and close with scope. |

The first six minutes are the audience's vocabulary investment. Protect them. The demo is a proof of the story, not a second story.

---

## Slide 1 · The Graph Is Guilty

**Time:** 00:00–00:45  
**Purpose:** Open the case and establish the promise.
**Case question:** Can a graph be held accountable?

### Say

Good morning. This is *The Graph Is Guilty*: a story about building a testable fraud-investigation game in Python.

The title is unfair to graphs. They can show connections, routes and suspicious similarity. They cannot tell us what a person meant, which role they played, or whether an accusation is justified.

That is the design problem: let a player investigate a fictional case, spend limited resources, make mistakes and receive an honest receipt.

This is game architecture with the graph as a specialist witness.

[Pause briefly.]

The witness has excellent credentials and a history of overreacting to shared addresses.

### Transition

Before opening the architecture, let me show you the game the architecture has to keep honest.

---

## Slide 2 · The game

**Time:** 00:45–02:30  
**Purpose:** Explain the player’s goal before naming components.
**Case question:** What does the player actually do?

### Audience cue

Ask for a quick show of hands: “If you had three credits left, would you buy an identity comparison or a graph expansion?” Do not resolve it yet; bring the choice back on Slide 12 when the ledger makes the trade-off concrete.

### Say

Fraud Graph Arena is a browser game about fictional fraud investigations. The data is synthetic; the reasoning is deliberately serious.

The player receives records, documents, transactions and relationships. They begin with a known record, or seed, and decide what to investigate next.

Our running Academy example is *The Circular Collar*: two Cipher Corgi records that should merge, a similar-name Cypher Corgi, a shared bakery and a circular payment pattern. It is a compact case with exactly the kind of tempting ambiguity that makes the boundaries worth building.

They may compare identities, inspect shared fields, expand a bounded neighbourhood, or record a manual hypothesis when the system has not published a relationship they suspect.

The job is to build a defensible case: identify relevant actors, explain their roles, reconstruct what happened and connect claims to evidence.

The player is not asked to find the biggest node and shout “fraud”. That is centrality with a law degree from a cereal box.

The evaluator scores after the player acts. The game can be strict without showing the answer key, and the evidence does not move the goalposts.

That is the engineering question: useful analysis without pretending it is a verdict.

### Emphasise

The audience should leave this slide knowing three things: the data is synthetic, the player makes choices, and the evaluator comes later.

### Transition

That player journey is a loop. Every turn in the loop creates a state change that the system has to explain.

---

## Slide 3 · The investigation loop

**Time:** 02:30–04:30  
**Purpose:** Give the audience a concrete mental model of one round.
**Case question:** What counts as an action?

### Say

Here is one round in the full design. The player starts from a seed: revealed evidence with a deterministic starting point, not a random edge that happened to render first.

Then the player asks an identity or graph question. The backend checks whether the round allows it and whether the player can afford it.

Next, the player inspects the result: supporting edges, relationship families, provenance and publication limits.

Then they save a hypothesis. A suspicion that lives only in a browser component is not a case file; it is a rumour with excellent CSS.

Finally, the player submits. The evaluator compares the frozen claim with protected truth and produces a receipt with score, ending, budget and runtime.

The important phrase is “accountable state change”. Selection changes the view; it does not spend credits. A provider result is not truth because it arrived quickly, and a retry is not a second charge because the network got nervous.

### Transition

The loop is simple enough to play. The case model has to be precise enough to stop every clue becoming a conclusion.

---

## Slide 4 · Case anatomy

**Time:** 04:30–06:00  
**Purpose:** Separate records, relationships, hypotheses and verdicts.
**Case question:** When does a clue become a claim?

### Say

The game keeps four layers separate because the same object means different things at different stages.

A record is a stored observation. It might be a transaction, a document, a phone number or a company filing.

A relationship is a published connection between observations. It needs a type and provenance: where did it come from, and what does it support?

In *The Circular Collar*, the shared bakery address is exactly the kind of clue that tempts a shortcut. It may explain why records are connected; it does not, by itself, explain who controls the payment cycle.

A hypothesis belongs to the player. It interprets the evidence and may remain unresolved.

A verdict belongs to the evaluator. It is the result of comparing the submitted case with protected truth and the scoring rules.

This separation does formal work: a shared phone number is not guilt, a large component is not a mastermind, and a candidate identity is not a canonical merge.

Roles also need context: the same person may be an employee in one record and an authorised signatory in another. A role is not a permanent costume.

The contract keeps asking what the relationship actually supports.

### Transition

Once those rules existed, I could explain why the project started. The origin is a small example of one talk causing another talk.

---

## Slide 5 · The origin story

**Time:** 06:00–07:30  
**Purpose:** Connect the game to the earlier data-forensics experiment.
**Case question:** What gap turned a pipeline into a game?

### Say

In Spanish we have a saying: *one wedding leads to another*. In my case, one talk led to another. The second one acquired a dog, a budget and an unreasonable number of notebooks.

The first experiment was a data-forensics article about Databricks, Zingg and GraphFrames. The story was familiar to anyone who has had to reconcile data that insists it has never met itself: duplicate profiles, variant names, suspiciously shared contact details and a network that becomes interesting precisely when the tables stop agreeing.

The article explained the pipeline. Databricks prepared and queried the case material. Zingg proposed candidate identity relationships. GraphFrames exposed structure.

But while writing it, I kept noticing a missing piece. The reader could see the tools, but the reader did not have to decide what to ask next. There was no cost to curiosity. There was no saved hypothesis. There was no moment where a person had to defend a conclusion and accept the possibility of being wrong.

That gap became the experiment. What if the investigation itself became playable?

Fraud Graph Arena is the answer so far. It adds bounded actions, costs, provenance, protected truth and evaluation around the analytical tools.

### Transition

That answer needed an application shape that could hold several kinds of authority without turning them into one enormous object called GameEngine.

---

## Slide 6 · System architecture

**Time:** 07:30–09:00  
**Purpose:** Introduce the modular monolith and the main seams.
**Case question:** Where does each decision live?

### Say

The first architectural decision was deliberately unglamorous. We chose a modular monolith.

That means one deployable application with clear modules and explicit public contracts. It does not mean one giant class with a hat saying “I contain the entire game”.

The browser handles rendering, focus, interaction and local drafts. The application API owns the lifecycle and commands. Case packages own the records, rules, evidence and versions. Provider ports isolate identity and graph capabilities. The evaluator owns protected truth, scoring and the ending.

The benefit is not that the diagram looks tidy. The benefit is that a decision has a home.

The composition root chooses which adapter satisfies a port. A deterministic in-memory repository can support a focused test. SQLite can support a durable journey. A qualified external provider can be introduced when the boundary and the receipt are ready.

Microservices would have been possible. They would also have introduced network failure, deployment coordination and distributed debugging before the product had proved that a player could finish one case.

The modular monolith keeps the feedback loop short. The boundaries keep the modules from borrowing each other’s authority.

### Transition

The next question is more important than the box diagram: who owns each decision, and which drawer must remain locked?

---

## Slide 7 · Authority map

**Time:** 09:00–10:45  
**Purpose:** Explain component responsibilities and forbidden coupling.
**Case question:** Who is allowed to decide what?

### Say

This map describes ownership.

The browser owns the view, focus and local drafts. It does not own credits, hidden truth or case availability. A refresh may remember the panel; it may not restore spent credits.

The round service owns lifecycle and state: active round, case version and valid commands. It is not the source of truth for case material.

The case package owns content and rules. It describes the case and its relationships; it does not award a score.

Identity and graph gateways own analytical publication. They can return candidates, components, paths and motifs; they cannot decide guilt or mutate canonical identity.

The evaluator owns the final comparison. It reads protected truth after submission and calculates the outcome; it must not rewrite the submission.

This is the architecture in plain language: each component has a job, and each component has a drawer it must refuse to open.

### Best-practice line

If nobody can say who owns a fact, the browser will eventually steal it.

### Transition

Authority needs a shared vocabulary. That is why the case package and canonical model matter.

---

## Slide 8 · Case package and provenance

**Time:** 10:45–12:15  
**Purpose:** Explain canonical data, publication and versioning.
**Case question:** Can one case survive several providers?

### Say

A case is content with a version. The package carries the records, documents, starting evidence, analytical publications, costs and protected evaluator truth.

The source layer preserves the original values and identifiers. That matters because analytical normalisation is useful for comparison, but it must not erase the material that produced the comparison.

The canonical layer gives different cases one vocabulary. A case can arrive with `company_id`, `organisation_key` or `party_ref`, but the game should not need a new dialect every time somebody changes the spelling of organisation.

The analytical layer contains candidate pairs and graph outputs. It should record provenance, time and confidence. The publication layer exposes a player-safe projection. The truth layer remains behind the evaluator boundary.

The round binds all of this to a case identifier, snapshot version and scoring version. That lets us answer a surprisingly important question later: what exactly did the player investigate when they made this submission?

If the player needs the evaluator's private provenance to understand a published record, the boundary has leaked.

### Transition

With the data contract in place, we can invite Zingg to do one specific job: propose candidate identity relationships.

---

## Slide 9 · Zingg at the boundary

**Time:** 12:15–14:00  
**Purpose:** Explain entity resolution, labels and runtime honesty.
**Case question:** What does identity resolution actually publish?

### Say

Zingg is a supervised entity-resolution tool. Matching records is not the same as cleaning strings, so it needs labelled examples and domain judgement.

We configure comparison fields, then label examples as MATCH, NON-MATCH or UNSURE. The hard negative matters: similar names and conflicting contact details are where an overconfident system must learn restraint.

In the running case, the two Cipher Corgi records are the positive pair; Cypher Corgi is the lookalike that stays separate. “Similar” and “same” must be visibly different outcomes.

The model scores pairs and produces links. FGA publishes candidate identity relationships with provenance; the game decides what the player sees, what it costs and what evidence is required.

The runtime receipt matters more than the provider name. In the current slice, the deterministic fallback is explicit: `actual_engine_run=false`. That is not an embarrassing footnote; it is the truthful description of the witness who actually spoke.

The fallback can be useful. It cannot borrow Zingg’s identity and pretend a famous engine appeared in the basement.

A name is evidence. A name is not a confession.

### Transition

Once we have candidate pairs, GraphFrames helps us ask what those edges do together.

---

## Slide 10 · GraphFrames at the boundary

**Time:** 14:00–15:45  
**Purpose:** Explain graph construction and the SPIP.
**Case question:** What does a graph query prove?

**Presenter check (not spoken):** The result email records 14 binding `+1` votes, 9 non-binding `+1` votes and no `-1` votes. The wording “approved unanimously” is supported by the result: [SPIP result](https://www.mail-archive.com/dev@spark.apache.org/msg36689.html).

### Say

The current Academy exposes a deterministic, player-safe graph projection. The GraphFrames boundary describes how a qualified provider would turn filtered relationships into bounded structural questions.

Candidate pairs become typed, bounded edges. Connected Components can group a structure, paths can show routes and motifs can expose a pattern worth inspecting. That is the design contract; the current demo must not pretend a remote GraphFrames job ran when it did not.

The running case gives us a useful contrast: a directed Alpha → Beta → Gamma → Alpha payment cycle, and a shared bakery connection that should remain benign. The same graph can contain both evidence and a trap.

The semantic boundary is crucial. A connected component is graph structure, not automatically one real-world person. A ranking is a lead, not a conviction.

The backend owns the limits: depth, node count, relationship count and result size. They keep the investigation readable and stop us asking for the entire kennel at once.

And the plot twist: the Spark Project Improvement Proposal, or SPIP, to bring GraphFrames into Apache Spark was approved unanimously. The platform can adopt the library; FGA still has to own the meaning of the evidence and name the runtime that answered.

Graph analytics is a measuring instrument, not a judge.

### Transition

If the graph can answer everything, the player can decide nothing. The next design is the boundary around the graph.

---

## Slide 11 · Bounded graph investigations

**Time:** 15:45–17:15  
**Purpose:** Explain limits, scope and graph interaction.
**Case question:** How much graph is enough?

### Say

The whole case may contain a lot of relationships. Showing all of them at once is technically honest and operationally useless.

The player starts from already-revealed evidence. The initial view is deterministic. Expansion is an action. It can be limited by depth, nodes, relationships and the type of question being asked.

This does two things. It keeps the graph readable, and it makes discovery accountable. The player knows that a new neighbourhood appeared because they requested a bounded capability, not because a hidden ranking decided to reveal a secret.

The interaction design matters as much as the graph data. Selection changes the view. It is not automatically an investigation action. The inspector shows the safe published meaning. Zoom and pan change the furniture. They do not change the evidence.

We learned this the hard way. A graph panel designed for one screenshot can become unusable when the viewport changes. A beautiful layout can place a transparent overlay over every button. A screenshot can have a perfect alibi and still block the entire investigation.

The best graph is the one the player can inspect, explain and leave with a receipt.

### Transition

Once questions are bounded, they can have a cost. That is where the ledger stops being infrastructure and becomes game design.

---

## Slide 12 · Economy and ledger

**Time:** 17:15–18:45  
**Purpose:** Explain credits, idempotency and retry behaviour.
**Case question:** What is curiosity worth?

### Say

The intended training-case economy starts with nine credits. Identity costs three; the planned GraphFrames analysis costs three.

The current Academy slice charges identity analysis. Its graph expansion is bounded, but it is not yet the final paid GraphFrames action. The ledger is the design contract; the demo shows which part has crossed into the application.

The budget makes the player choose. Unlimited questions are excellent for notebooks but poor at teaching investigative discipline.

Remember the choice I asked about: identity or structure? You cannot buy every interesting answer, so the system makes curiosity legible.

The ledger turns each question into an accounting trail: the backend checks the round and budget, records one charge, and returns evidence or a safe failure. The receipt makes the result replayable and auditable.

The important word is idempotency. A retry must not charge twice after a timeout, and a refresh must not restore spent credits with hope in its heart.

The ledger connects game tension, server authority and operational reliability. The player can be correct and still run out of biscuits; that is the cost of choosing which question matters next.

### Transition

The player has a budget and a hypothesis. We still need to explain how the system evaluates that hypothesis without leaking the answer in advance.

---

## Slide 13 · The truth wall

**Time:** 18:45–20:15  
**Purpose:** Explain protected truth, evaluator behaviour and ethics.
**Case question:** How do we evaluate without leaking truth?

### Say

The player sees records, published evidence, roles and saved hypotheses. The evaluator is designed to see the complete case truth, scoring rules and the consequences of overreach.

That separation is both a security boundary and a game-design boundary. In the current Academy UI, the player-facing journey stops before the final scoring screen. The truth wall exists in the case data and offline contracts; it is not a finished dashboard pretending to be live.

The player should be able to make a bad inference while using real evidence. The future evaluator should be able to say why the inference was weak without changing the evidence after the fact.

A review can remain unresolved. A relationship can support a claim without becoming a canonical merge. Harmful overreach is a designed ending, not a free mistake that the score quietly ignores.

This is why the hidden answer key must remain hidden until after the action. If the player can read the truth wall through a tooltip, the game is not testing investigation. It is testing eyesight.

### Transition

The truth wall is meaningful only if the rest of the journey is reproducible. That is the role of the Academy.

---

## Slide 14 · The Academy as laboratory

**Time:** 20:15–21:45  
**Purpose:** Explain deterministic development and testing evidence.
**Case question:** How do we know the experiment is alive?

### Say

The Academy is a safe case that teaches the loop before ranked cases exist. It is also the laboratory where the contracts can be tested without the full case library adding noise.

The fixture is deterministic. The public contract is checked. Modules are tested through their boundaries. The browser runs a real journey. A qualification receipt records what happened and what did not happen.

The current repository snapshot exposes 229 collected Python tests, 63 passing frontend tests and 15 browser-level end-to-end scenarios. Those numbers are not a magic quality score. They are different witnesses for different claims.

A unit test can show that a module behaves. An API test can show that a boundary responds. A browser test can discover that somebody installed a corridor against a brick wall. A qualification receipt can say whether the analytical provider actually ran.

The line `actual_engine_run=false` is especially valuable. It prevents a deterministic test double from impersonating a provider. A test double is a useful witness and a terrible impersonator.

### Transition

The Academy also taught us which design decisions were worth keeping when the system became less imaginary.

---

## Slide 15 · Best practices that survived

**Time:** 21:45–23:15  
**Purpose:** Consolidate durable engineering practices.
**Case question:** Which decisions survived contact with reality?

### Say

The most durable decisions are small and unfashionable.

Canonical contracts give the modules one vocabulary. Idempotent commands make retries safe. Protected truth stops the UI from becoming an accidental answer key. Versioned releases let us explain which case, snapshot and scoring rules a player actually used.

We also learned to build one complete end-to-end slice before designing twenty empty rooms. A working journey exposes ownership, persistence, navigation and evidence boundaries while they are still cheap to change.

Adapters should be replaceable, but replaceability needs qualification. A port is not proof that a provider ran. A green fallback test proves the fallback boundary. It does not prove a remote SQL Warehouse executed GraphFrames or that Zingg trained a model somewhere beyond the laptop.

Logs and receipts are part of the product. They let the player, the developer and the future maintainer agree about what happened.

The general practice is simple: make the boundary explicit, make the decision reproducible, and name the shortcut while it is still a shortcut.

Boring is a superpower when the network blinks.

### Transition

The practices came from failures. The next page contains the false starts we would prefer to remember before somebody calls them features.

---

## Slide 16 · Pitfalls and false starts

**Time:** 23:15–25:00  
**Purpose:** Make the failures useful and memorable.
**Case question:** What did the failures actually teach us?

### Say

The early versions produced several small architectural alibis.

We designed too many screens before furnishing one complete journey. The board looked impressive while the game underneath was still a polite collection of placeholders.

We sized the graph for a screenshot instead of for a viewport. That produced a layout that looked perfect in one capture and became a cramped evidence cupboard everywhere else.

We let the browser know facts that belonged to the backend. A refresh then made an investigation disappear. The bug looked like a frontend inconvenience. It was actually a state-ownership problem.

We also had a provider-name problem. A deterministic fallback could return a plausible result, and the UI could accidentally make it look as if an external engine had run. The fix was not a more confident label. The fix was an explicit runtime receipt.

These failures taught the same lesson from different angles: fix the boundary before fixing the polish.

A placeholder behind a real contract is cheap to replace. An impressive capability spread across imaginary boundaries is expensive to untangle.

And yes, a screenshot can have a perfect alibi and still block every button.

### Transition

Now I will run one case quickly. The demo is deliberately small because the receipt matters more than the fireworks.

---

## Slide 17 · Live slice: seed to evidence

**Time:** 25:00–28:00  
**Purpose:** Demonstrate the implemented Academy path and name the frontier honestly.
**Case question:** What can the current build prove?

### Before clicking

Say:

I will follow the deterministic browser-check route: home, “Choose your trench coat”, “Detective Academy”, `ACADEMY_T02 — The Circular Collar`, “Open training case”, “Next page”, then “Enter the Academy”.

I will narrate authority: the browser asks, the backend decides. We will see evidence, cost and runtime honesty; the evaluator remains off-screen because there is no public scoring screen yet.

### Demo sequence

1. **Open the route.** Show `ACADEMY_T02`, *The Circular Collar*, and the initial budget.

   Say: “This is deterministic, spoiler-safe and specific enough to fail in interesting ways. I am not hoping a random graph writes the plot.”

2. **Enter the Academy.** Point to the seed and published graph.

   Say: “The seed is revealed; the evidence is not mine to invent. This is a player-safe projection, not the evaluator's answer key.”

3. **Run identity comparison.** Spend three credits.

   Say: “This crosses the identity gateway. Three credits buy explainable candidates, not a verdict.”

4. **Review the candidates.** Show agreement, disagreement, provenance and the runtime receipt.

   Say: “`actual_engine_run=false`: the deterministic fallback is the witness. Reviewing a candidate does not create a canonical merge.”

5. **Expand Blue Bowl Bakery.** Keep the expansion bounded.

   Say: “This is bounded interaction around the published graph, not a paid GraphFrames job running in this browser.”

6. **Record a manual hypothesis.** Choose two records and a typed relationship.

   Say: “This is a player note, not source evidence. It costs no credits and does not rewrite the graph.”

7. **Open history and receipts.** Point to the charge, runtime mode and hypothesis.

   Say: “The receipt says what this build can prove: request, cost, runtime and hypothesis. It does not invent a score.”

### If the live demo fails

Say:

The application has become an additional case study. I will switch to the deterministic walkthrough: route, authority check, evidence, runtime receipt, hypothesis history and explicit frontier.

Do not spend more than twenty seconds debugging live. A talk about honest boundaries should not end with the speaker negotiating with a loading spinner.

### Transition

The demo is deliberately smaller than the design. That gap is not hidden debt; it is the next boundary we can discuss honestly.

---

## Slide 18 · MVP and the wider kennel

**Time:** 28:00–30:00  
**Purpose:** Close with scope, honesty and the next projects.
**Case question:** What is deliberately not built yet?

### Say

The current MVP is not “we drew all the boxes”. It is a reproducible Academy slice with fences around the evaluator and provider actions that are not public yet.

The current snapshot contains 13 cases, 35,874 records and 80,349 relationships. Those numbers describe the case library at this point in the experiment. They do not mean that every future case, provider or feature is finished.

The omissions matter. Final scoring, collaboration, AI hints, authoring and a community case library are not built. Each omission is safer than a feature badge hiding an untested boundary.

The dog has opened three more folders.

Synthetic Data Agent explores believable data without handing over the family silver. Ronin explores a wider open-source Data and AI platform and its diagnostics. Angelic Articles is where the case files and the lessons become public.

The common thread is not a particular library. It is a working habit: draw the boundary, keep the provenance, name the shortcut and leave a receipt.

So I will end with a question rather than a verdict.

Which part of your data stack would you let the dog inspect first?

Thank you. The case is open.

---

## Appendix · Short emergency version

If the talk is reduced to 20 minutes, keep this sequence:

1. Slide 1: the graph is a witness, not a judge.
2. Slide 2: the player builds a case from synthetic records.
3. Slide 3: the investigation loop.
4. Slide 6: modular monolith and seams.
5. Slide 7: authority map.
6. Slide 9: Zingg proposes candidate identities.
7. Slide 10: GraphFrames exposes structure, with the unanimous SPIP note.
8. Slide 12: credits and ledger.
9. Slide 13: protected truth and evaluation.
10. Slide 17: demo from seed to evidence and an honest frontier.
11. Slide 18: MVP and next projects.

Cut the detailed provenance explanation, the bounded graph comparison and the best-practices catalogue. Keep one failure story: the beautiful board that did not actually work.

## Appendix · Useful phrases to repeat

- “A relationship is not a verdict.”
- “The player can be wrong. The system cannot move the goalposts.”
- “The provider can publish a candidate. The evaluator owns the conclusion.”
- “A fallback can be useful without pretending to be the engine.”
- “If the action leaves no receipt, it did not happen.”
- “The current build can prove what ran; the evaluator is the next boundary.”
- “Boring is a superpower when the network blinks.”

## Open decisions for the next rehearsal

- [x] Freeze the route from the browser check: home → Choose your trench coat → Detective Academy → ACADEMY_T02 / The Circular Collar → Open training case → Next page → Enter the Academy.
- [x] Verify the GraphFrames SPIP result: 14 binding +1s, 9 non-binding +1s and no -1s; the wording “approved unanimously” is supported by the result email.
- [ ] Decide whether the audience needs one extra sentence about Databricks or whether its role is already clear from Slide 5.
- [ ] Read the script aloud once with a timer and mark the first cut rather than improvising a panic cut on stage.
- [ ] Rehearse the frozen route live and capture one short fallback recording or screenshot sequence, while keeping the live path as the preferred version.
