const slides = [
  {
    title:"The Graph Is Guilty", subtitle:"Engineering a testable fraud investigation game in Python", question:"Can a graph be held accountable?", section:"Opening case file", time:"00:00–00:45", image:"{{IMAGE_01}}", alt:"Vintage detective dossier showing a wedding invitation leading to a conference microphone, case files and a graph", layout:"center", cover:true,
    bullets:["A game before a dashboard","Architecture as evidence","A dog with a ledger"],
    callout:"A graph can find relationships. It cannot pronounce a verdict.",
    sources:[{label:"PyData talk",href:"https://pretalx.com/pydata-global-2026/talk/EPRCGJ/"}]
  },
  {
    title:"Your first case", subtitle:"The Circular Collar · Detective Academy", question:"Which two records would you compare first?", section:"01 · THE PLAYER", time:"00:45–02:30", image:"{{IMAGE_02}}", alt:"Hercule’s original notebook with the case premise and the golden rule about relationships", layout:"right",
    body:"You play the detective. Start with a visible clue, spend credits on questions and build a case from the evidence you uncover.",
    diagram:{kind:"case-board",title:"Three records on your desk",rows:[{label:"01",items:["Cipher Corgi","Company registry"]},{label:"02",items:["C. Corgi","Filing portal"]},{label:"03",items:["Cypher Corgi","Civil registry"]}]},
    callout:"Vote now. The evidence arrives on slide 9. You have nine credits. An identity comparison costs three.",
    sources:[{label:"FGA 00",href:"https://angelic-articles.com/fga/00-the-game-starts-here/"}]
  },
  {
    title:"What a turn looks like", subtitle:"From a visible clue to a saved hypothesis", section:"02 · THE PLAYER", time:"02:30–04:30", image:"{{IMAGE_03}}", alt:"Detective notebook showing the Academy journey from launch to a persisted round", layout:"left",
    diagram:{kind:"steps",title:"One investigation turn",items:[{label:"Look",text:"open a visible record"},{label:"Ask",text:"request an identity comparison"},{label:"Inspect",text:"check which fields agree"},{label:"Save",text:"record your hypothesis"}]},
    bullets:["Selecting a record is free","The server records charges and results","The full design lets the player submit a final case for scoring"],
    callout:"A saved hunch belongs in your notebook. The source records stay intact.",
    sources:[{label:"FGA 01",href:"https://angelic-articles.com/fga/01-its-alive-but-it-does-nothing/"}]
  },
  {
    title:"What counts as evidence?", subtitle:"Four layers keep a clue from becoming a verdict", question:"When does a clue become a claim?", section:"03 · GAME DESIGN", time:"04:30–06:00", image:"{{IMAGE_04}}", alt:"Detective notebook explaining the canonical model, provenance, roles and protected truth", layout:"right",
    body:"The same record can be a clue, a candidate or a misleading coincidence. The case model keeps those meanings explicit before we discuss any provider.",
    diagram:{kind:"layers",title:"Four layers of meaning",items:[{label:"Records",text:"stored observations from the case"},{label:"Relationships",text:"published links with provenance"},{label:"Hypotheses",text:"player-owned claims under review"},{label:"Verdict",text:"evaluator-owned outcome"}]},
    bullets:["A person can have several roles in one case","Shared fields need context and supporting evidence","The UI never upgrades a lead into a verdict"],
    callout:"A red node is a question mark with excellent marketing.",
    sources:[{label:"FGA 04",href:"https://angelic-articles.com/fga/04-the-dog-ate-my-data-contract/"},{label:"FGA 14",href:"https://angelic-articles.com/fga/14-nobody-expects-the-fraud-inquisition/"}]
  },
  {
    title:"The origin story", subtitle:"One wedding leads to another", question:"What gap turned a pipeline into a game?", section:"04 · ORIGIN", time:"06:00–07:30", image:"{{IMAGE_05}}", alt:"Data crime scene showing duplicate records, identity clues and a graph emerging from a conference talk", layout:"left",
    body:"The project began as a data-forensics article about duplicate profiles, entity resolution and graph analysis. The article explained the pipeline. The game asks what happens when a reader has to operate it.",
    diagram:{kind:"steps",title:"How the idea changed shape",items:[{label:"Article",text:"explain the tools"},{label:"Gap",text:"where is the decision?"},{label:"Experiment",text:"make it playable"},{label:"FGA",text:"leave a receipt"}]},
    bullets:["Databricks prepared the case material","Zingg proposed identity candidates","GraphFrames exposed structure","FGA adds bounded action, cost and evaluation"],
    callout:"A talk about the tools became a game about the boundaries.",
    sources:[{label:"Origin article",href:"https://medium.com/towards-data-engineering/%EF%B8%8F-data-forensics-with-databricks-zingg-and-graphframes-4474b61f3655"}]
  },
  {
    title:"The whole game, in one picture", subtitle:"One Python application: investigation is playable, scoring is designed next", section:"05 · ARCHITECTURE MAP", time:"07:30–09:00", image:"{{IMAGE_06}}", alt:"Detective Perrot beside a notebook on the canonical case model", layout:"left",
    badge:"PLAYABLE NOW · INVESTIGATION LEFT / DESIGNED NEXT · SCORING RIGHT", compact:true,
    diagram:{kind:"architecture",entry:["Browser","Player selects a clue, asks a question or submits a case"],core:["Game API + round service","Check permissions and budget. Save round state, credits and action history."],
      lanes:[
        {label:"During investigation",nodes:[["Versioned case package","Supplies published records and evidence"],["Analytics adapters, when needed","Zingg for identity candidates. GraphFrames for graph patterns."]],result:"Return visible evidence and the action receipt"},
        {label:"After final submission · design",nodes:[["Frozen case file","The player’s claims and cited evidence"],["Evaluator + protected answer key","Apply scoring rules to the submitted case"]],result:"Return score and ending"}
      ]},
    sources:[{label:"FGA 00",href:"https://angelic-articles.com/fga/00-the-game-starts-here/"},{label:"FGA 01",href:"https://angelic-articles.com/fga/01-its-alive-but-it-does-nothing/"}]
  },
  {
    title:"Authority map", subtitle:"Every component has a job and a forbidden drawer", question:"Who is allowed to decide what?", section:"06 · ARCHITECTURE", time:"09:00–10:45", image:"{{IMAGE_07}}", alt:"Detective case file showing canonical tables, import boundaries, persistence and recovery tests", layout:"right", dense:true,
    body:"The useful question is the decision a module must own and the decision it must refuse.",
    diagram:{kind:"matrix",title:"Who owns the decision?",headers:["Component","Owns","Must not decide"],rows:["Browser|view, focus, local draft|credits, truth, case availability","Round service|lifecycle and state|source truth, provider internals","Case package|content and rules|player score","Identity or graph gateway|analytical publication|guilt, roles, verdict","Evaluator|final comparison|rewrite the submission"]},
    bullets:["A refresh rebuilds server state. It cannot restore spent credits","Gateways publish candidates. The evaluator owns the conclusion"],
    callout:"Permissions are part of the game design.",
    sources:[{label:"FGA 00",href:"https://angelic-articles.com/fga/00-the-game-starts-here/"},{label:"FGA 05",href:"https://angelic-articles.com/fga/05-the-case-of-the-copycat-tables/"}]
  },
  {
    title:"Case package and provenance", subtitle:"One vocabulary across sources, cases and providers", question:"Can one case survive several providers?", section:"07 · CONTENT", time:"10:45–12:15", image:"{{IMAGE_08}}", alt:"Detective notebook showing a case factory, canonical model, evidence publication and versioned cases", layout:"left",
    compact:true,
    body:"A case is content with a version. The package carries records, evidence, costs and evaluator truth.",
    diagram:{kind:"stack",title:"From source material to player evidence",items:[{label:"Source",text:"preserve originals and identifiers"},{label:"Canonical",text:"share vocabulary and roles"},{label:"Analytical",text:"candidate pairs and graph outputs"},{label:"Publication + truth",text:"safe projection outside the evaluator vault"}]},
    bullets:["Keep original and analytical values side by side","Bind the round to case_id, snapshot_version and scoring_version"],
    callout:"Provenance should explain the evidence without leaking the answer key.",
    sources:[{label:"FGA 04",href:"https://angelic-articles.com/fga/04-the-dog-ate-my-data-contract/"},{label:"FGA 05",href:"https://angelic-articles.com/fga/05-the-case-of-the-copycat-tables/"},{label:"FGA 12",href:"https://angelic-articles.com/fga/12-case-me-if-you-can/"}]
  },
  {
    title:"Zingg at the boundary", subtitle:"Candidate identity needs training examples and a named runtime", question:"What does identity resolution actually publish?", section:"08 · IDENTITY", time:"12:15–14:00", image:"{{IMAGE_09}}", alt:"Zingg detective notebook explaining normalisation, match labels, candidate identity and a deterministic fallback", layout:"right", dense:true,
    badge:"actual_engine_run=false · deterministic fallback is explicit",
    body:"Zingg is a supervised entity-resolution tool. It helps produce candidate matches. The game still decides how a candidate becomes evidence.",
    diagram:{kind:"compare",title:"The answer to our opening vote",left:{label:"Cipher and C. Corgi",text:"Verified phone and email agree. Strong identity evidence."},right:{label:"Cipher and Cypher",text:"Similar name. Different contact details and registry evidence."}},
    bullets:["Zingg learns from labelled matches and non-matches","Keep unsure examples for review. Publish results with their sources."],
    sources:[{label:"FGA 09",href:"https://angelic-articles.com/fga/09-zingg-me-a-river/"}]
  },
  {
    title:"GraphFrames at the boundary", subtitle:"Choose the relationship type before looking for a pattern", question:"What does a graph query prove?", section:"09 · GRAPH", time:"14:00–15:45", image:"{{IMAGE_10}}", alt:"GraphFrames detective notebook showing pairs, components, neighbourhoods, paths, limits and receipts", layout:"left", dense:true,
    badge:"DESIGN BOUNDARY · GRAPHFRAMES SPIP · UNANIMOUSLY APPROVED",
    body:"The Spark Project Improvement Proposal (SPIP) to bring GraphFrames into Apache Spark passed unanimously. The Academy exposes a deterministic graph. A qualified adapter would answer bounded structural questions. The evaluator still needs evidence and roles.",
    diagram:{kind:"compare",title:"Two patterns in the same case",left:{label:"Directed payments",text:"Alpha pays Beta. Beta pays Gamma. Gamma pays Alpha."},right:{label:"Shared infrastructure",text:"Gamma and Blue Bowl Bakery use the same registered office."}},
    bullets:["Connected Components group structure, not people","A path can reveal a payment cycle. A shared hub can stay benign","Depth, volume and runtime must be explicit"],
    callout:"Graph analytics is a measuring instrument, not a judge.",
    sources:[{label:"FGA 10",href:"https://angelic-articles.com/fga/10-graphframes-of-mind/"},{label:"GraphFrames motifs",href:"https://graphframes.io/04-user-guide/04-motif-finding.html"},{label:"SPIP result",href:"https://www.mail-archive.com/dev@spark.apache.org/msg36689.html"}]
  },
  {
    title:"Bounded graph investigations", subtitle:"The player sees a useful slice, not the entire kennel", question:"How much graph is enough?", section:"10 · INTERACTION", time:"15:45–17:15", image:"{{IMAGE_11}}", alt:"Bounded graph notebook comparing a hairball with a focused neighbourhood and an inspectable evidence flow", layout:"right",
    body:"A whole-case hairball is technically honest and operationally useless. The game reveals a controlled neighbourhood and makes expansion an action with explicit limits.",
    diagram:{kind:"compare",title:"The same data, two experiences",left:{label:"Whole case",text:"too many nodes, unreadable edges, accidental giant components"},right:{label:"Bounded view",text:"seeded, depth-limited, inspectable, reproducible"}},
    bullets:["Start from already-revealed evidence","Expand one hop or an authorised scope","A layout changes the view, not the evidence"],
    callout:"If the graph needs a legend the size of the graph, we lost.",
    sources:[{label:"FGA 07",href:"https://angelic-articles.com/fga/07-every-node-you-take/"}]
  },
  {
    title:"Economy and ledger", subtitle:"Every analytical question leaves an accounting trail", question:"What is curiosity worth?", section:"11 · SYSTEM", time:"17:15–18:45", image:"{{IMAGE_12}}", alt:"Evidence notebook showing nine credits, investigation costs, a ledger, endings and immutable submission", layout:"left",
    compact:true, dense:true,
    badge:"DESIGN CONTRACT · 9 credits − 3 identity − 3 GraphFrames = 3",
    body:"The intended economy makes analytical questions scarce. The current Academy slice charges identity analysis. Graph expansion is bounded, and the GraphFrames charge belongs to the next integration.",
    stats:[{value:"9",label:"starting credits"},{value:"3",label:"identity analysis"},{value:"3",label:"planned GraphFrames"}],
    diagram:{kind:"ledger",title:"One command, one accounting trail",items:[{label:"Request",text:"player asks for a capability"},{label:"Authorise + charge",text:"round and budget are checked once"},{label:"Result",text:"evidence or a safe failure"},{label:"Receipt",text:"replay and audit remain possible"}]},
    bullets:["A retry reuses the result and leaves the balance unchanged"],
    callout:"You can be right and still run out of biscuits.",
    sources:[{label:"FGA 11",href:"https://angelic-articles.com/fga/11-money-for-nothing-evidence-for-everything/"}]
  },
  {
    title:"The truth wall", subtitle:"Evidence is player-visible. Ground truth stays behind the evaluator.", question:"How do we evaluate without leaking truth?", section:"12 · EVALUATION", time:"18:45–20:15", image:"{{IMAGE_13}}", alt:"Ethical graph investigation notebook showing lead, role, truth wall, review and adjudication", layout:"right", dense:true,
    badge:"DESIGN BOUNDARY · evaluator is not exposed in the current Academy UI",
    body:"The intended game submits a hypothesis built from published evidence. The evaluator then compares it with protected case truth, records score and ending, and keeps the answer key out of the player's view.",
    diagram:{kind:"split",title:"Two views of the same case",left:{label:"Player view",text:"records, evidence, roles and saved hypotheses"},right:{label:"Evaluator view",text:"complete truth, scoring rules and harm penalties"}},
    bullets:["Player-safe evidence and protected truth are separate layers","A review can stay unresolved. It does not become a canonical merge","The scoring wall is designed, not yet a public screen"],
    callout:"A hidden answer key helps only if it stays hidden until after the action.",
    sources:[{label:"FGA 14",href:"https://angelic-articles.com/fga/14-nobody-expects-the-fraud-inquisition/"}]
  },
  {
    title:"The Academy as laboratory", subtitle:"A safe case teaches the loop before ranked cases exist", question:"How do we know the experiment is alive?", section:"13 · TESTING", time:"20:15–21:45", image:"{{IMAGE_14}}", alt:"Testing notebook showing deterministic fixtures, contracts, browser checks and qualification receipts", layout:"left", dense:true,
    body:"The Academy gives the system a deterministic micro-case, a spoiler-free journey and a place to test contracts before the full case library arrives.",
    diagram:{kind:"matrix",title:"What each test can prove",headers:["Test","Example","What it catches"],rows:["Unit|Compare the same pair twice|Unstable results","Contract|Inspect the workspace response|Protected data in a public response","Integration|Retry one paid comparison|Duplicate charges","Browser|Leave and reopen the same round|Lost state or broken navigation"]},
    bullets:["Repeat the same fixture and get the same result","Test public contracts, not private drawers","Record what did not run: actual_engine_run=false"],
    callout:"A test double is a useful witness and a terrible impersonator.",
    sources:[{label:"FGA 16",href:"https://angelic-articles.com/fga/16-test-me-baby-one-more-time/"}]
  },
  {
    title:"Best practices that survived", subtitle:"The boring decisions kept the case playable", question:"Which decisions survived contact with reality?", section:"14 · PRACTICE", time:"21:45–23:15", image:"{{IMAGE_15}}", alt:"Release notebook showing reproducible cases, logs, boundaries and a controlled deployment path", layout:"right",
    diagram:{kind:"checklist",title:"The decisions worth keeping",items:[{label:"Canonical contracts",text:"one vocabulary across modules and cases"},{label:"Idempotent commands",text:"safe retries without double charges"},{label:"Protected truth",text:"no answer leak through the UI"},{label:"Versioned releases",text:"the same case can be replayed later"}]},
    bullets:["Build one end-to-end slice before twenty rooms","Keep adapters replaceable and qualified","Treat logs and receipts as part of the product"],
    callout:"Boring is a superpower when the network blinks.",
    sources:[{label:"FGA 01",href:"https://angelic-articles.com/fga/01-its-alive-but-it-does-nothing/"},{label:"FGA 19",href:"https://angelic-articles.com/fga/19-the-board-must-go-on/"}]
  },
  {
    title:"Pitfalls and false starts", subtitle:"Most failures looked like polish problems until they exposed ownership", question:"What did the failures actually teach us?", section:"15 · PITFALLS", time:"23:15–25:00", image:"{{IMAGE_16}}", alt:"Split detective evidence board showing false starts, a dead game board and a more honest tested system", layout:"left",
    compact:true,
    body:"Early versions exposed the leaks between what the screen suggested and what the system could prove.",
    diagram:{kind:"matrix",title:"The symptom and the lesson",headers:["Symptom","What it exposed","Better rule"],rows:["Too many screens|a beautiful empty board|build the journey before the rooms","Graph sized for one screenshot|buttons hidden by overlays|layout is part of interaction","Browser-owned facts|refresh lost the investigation|server state must win","Provider name used as proof|fallback looked real|name the runtime honestly"]},
    bullets:["Fix the boundary, then fix the styling","A placeholder behind a real contract is cheap to replace"],
    callout:"A screenshot can have a perfect alibi and still block every button.",
    sources:[{label:"FGA 02",href:"https://angelic-articles.com/fga/02-typewriter-of-the-living-dead/"},{label:"FGA 01",href:"https://angelic-articles.com/fga/01-its-alive-but-it-does-nothing/"}]
  },
  {
    title:"Live slice: seed to evidence", subtitle:"A three-minute demo of the implemented Academy path", question:"What can the current build prove?", section:"16 · DEMO", time:"25:00–28:00", image:"{{IMAGE_17}}", alt:"Bounded graph investigation showing a tangled graph becoming a focused neighbourhood under a magnifying glass", layout:"center", dense:true,
    badge:"CURRENT SLICE · player-safe evidence, bounded graph, identity fallback, hypothesis history",
    body:"The Circular Collar starts with nine credits and a small set of visible clues.",
    diagram:{kind:"steps",title:"Follow one investigation",items:[{label:"Compare",text:"9 to 6 credits. Inspect the candidate and runtime."},{label:"Expand",text:"One hop from Blue Bowl Bakery."},{label:"Hypothesis",text:"Save a claim about a link."},{label:"History",text:"Find the saved claim."}]},
    callout:"The live path ends at history. Scoring belongs to the design.",
    sources:[{label:"Local FGA app",href:"http://127.0.0.1:8000/"}]
  },
  {
    title:"MVP and the wider kennel", subtitle:"One experiment became a small ecosystem", question:"What is deliberately not built yet?", section:"17 · CLOSING", time:"28:00–30:00", image:"{{IMAGE_18}}", alt:"MVP detective notebook showing the playable journey, measured scope and folders for related projects", layout:"center", dense:true,
    body:"The current MVP is a reproducible Academy investigation slice with deliberate fences around the evaluator and future provider integrations. The same habit now appears in three neighbouring projects.",
    diagram:{kind:"columns",title:"The next folders on the desk",items:[{label:"Synthetic Data Agent",text:"believable data without handing over the family silver"},{label:"Ronin",text:"an open-source Data + AI platform and diagnostics"},{label:"Angelic Articles",text:"publish the case files and the lessons"}]},
    bullets:["Working now: identity analysis, bounded graph interaction and hypothesis history","Designed next: final scoring, richer provider actions and authoring UI","The common rule is simple: draw the boundary and keep the receipt"],
    callout:"Which part of your data stack would you let the dog inspect first?",
    sources:[{label:"FGA 20",href:"https://angelic-articles.com/fga/20-nothing-compares-2-mvp/"},{label:"Synthetic Data Agent",href:"https://angelic-articles.com/sda/"},{label:"Ronin",href:"https://github.com/SauronShepherd/ronin"},{label:"Angelic Articles",href:"https://angelic-articles.com/"}]
  }
];

const speakerNotes = [
  {
    cue: "Let the title sit for a beat, then give the audience their first assignment.",
    art: "Trace the rings, microphone and case folder. Save the wedding line for the origin story.",
    say: [
      "I’m Ángel. I’ve been building a fraud investigation game in Python. It started with a Spanish water dog in a trench coat. The coat was the easy part.",
      "The hard part was making sure the dog could show his work. If the board says two people are connected, I want to know what connects them, where that link came from and what I can reasonably claim about it.",
      "You’ll spend the next two minutes as the detective. I’ll take the keyboard back for the architecture. Fair warning: the dog keeps the coat."
    ]
  },
  {
    cue: "Point at records 1, 2 and 3. Ask the room to pick a pair and leave five seconds for a vote.",
    art: "Start at The Case in the upper left and read the Golden Rule below it. This page is the version-zero sketch. Return to the slide for the three names and the vote.",
    say: [
      "Welcome to Detective Academy. Your first case is The Circular Collar. Everything here is made up, including the companies. The problem will feel familiar to anyone who’s opened two databases and wondered whether they were talking about the same person.",
      "The company registry says Cipher Corgi. A filing portal says C. Corgi. The civil registry says Cypher Corgi. That last one has a Y. Apparently someone let the test data name itself.",
      "You have nine credits. An identity comparison costs three. Which pair would you check first: Cipher and C. Corgi, or Cipher and Cypher? Take a second and commit. You can change your mind when we see the evidence.",
      "The game starts with a few visible clues. You open records, ask questions and collect material for a case file. Eventually you want to explain what happened with enough evidence that someone else can check your reasoning. Let’s see what you actually do on a turn."
    ]
  },
  {
    cue: "Trace the four boxes in order. Pause between opening a record and requesting a comparison.",
    art: "Follow The Smallest Journey in the upper left. Point to Retain Round and explain why the player needs to be able to leave and return. Switch back for the actions inside a turn.",
    say: [
      "I click a name on the board. Its details open for free. The first charge happens when I ask the game to perform an identity analysis. That’s a request to the server, which checks that the round allows it and that I have the credits.",
      "The result brings back candidate pairs. I can open a pair and look for fields that agree or disagree. If I have a hunch after that, I can save it as a hypothesis. There’s room for uncertainty in that note, which is good news for the dog and anyone who’s ever guessed from a column name.",
      "The round history records what I asked, what it cost and what came back. A refresh should recover that history. In the full design, I eventually submit a frozen case file for scoring. Today’s Academy demo takes us as far as the saved hypothesis and its history."
    ]
  },
  {
    cue: "Use the four rows to classify one bakery clue. Ask what claim the address can actually support.",
    art: "Use section 5, Know the Witness, to point at the source label. Then point at the roles in section 6 and ask what the bakery address can support.",
    say: [
      "Let’s use Blue Bowl Bakery. The registry gives us an address for the bakery and an address for Gamma. Those entries are records. The game can publish a link saying both organisations used the same registered office. It should also tell you where it got that information. That’s provenance.",
      "Now suppose I write, ‘I think the bakery helped run the scheme.’ That sentence belongs to me. It’s a hypothesis, and I’ll need evidence that supports the specific role I’m claiming. Sharing an office service only establishes an address overlap. Otherwise half the businesses in a coworking space are about to have a terrible afternoon.",
      "A verdict belongs to the scoring system after submission. Keeping these four things separate lets the game preserve a useful clue and still give the player room to be wrong."
    ]
  },
  {
    cue: "Follow the article-to-game strip. Give the wedding line a brief pause.",
    art: "Point to the separate records around the magnifying glass. Ask what would make you put them together and where you would look for corroboration.",
    say: [
      "In Spanish we have a saying: one wedding leads to another. In my case, one talk led to another. By the second invitation I’d acquired a dog and a small accounting department.",
      "The earlier data-forensics experiment used Databricks for the data, Zingg to propose identity matches and GraphFrames to explore links. It gave me a way to show what happens when two profiles look like the same person and the surrounding records disagree.",
      "I wanted the audience to make the decision I used to make for them. Which query do you run first? Would you spend a third of your budget on it? How would you defend the result? Once somebody else could make those choices, I had to save the state, explain the evidence and keep the answers out of sight. That’s what turned the experiment into the game."
    ]
  },
  {
    cue: "Start at Browser and trace the left route. Cross to the right only when you say “submit”.",
    art: "Point to the data contract in Hercule’s paws. It gives the components a shared vocabulary. Return to the architecture diagram to trace the investigation and scoring routes.",
    say: [
      "Everything starts at the top. The left route is playable today. The right route is the scoring design we build next. The browser sends the request to the Python application. The round service checks what the player can do and keeps the budget and history. I chose one deployable application with modules because I wanted to get a round working before adding network calls between every box.",
      "Take the investigation route on the left. The versioned case package supplies the evidence. When the request needs analysis, an adapter can call an identity or graph provider. The game publishes the result the player is allowed to see and records what happened. Then we’re back at the board.",
      "Now jump to the right. When the player submits a final case, the evaluator reads the frozen claims and its protected answer key. In the full design it returns a score and an ending. Our live tour stays on the left. We’ll use the same picture to unpack who owns the state and what each specialist contributes."
    ]
  },
  {
    cue: "Use the browser row and round-service row to tell the refresh story.",
    art: "Use The Recovery Tests on the right page. Point out that the import ledger example is about case publishing. The player’s round history uses the same idea of recording durable facts.",
    say: [
      "Imagine the browser shows nine credits. I buy a comparison and the server brings that down to six. Then I refresh. Which number survives? Six. The browser can remember which panel was open. The server owns the balance and the round history.",
      "The other rows use the same idea. A case package defines content and rules. A provider can give me a suggested match or a pattern in the graph. The evaluator handles the final comparison against protected truth when a case is submitted. The browser has enough information to display each result it’s allowed to show.",
      "This gives us a practical test. Refresh after a paid action and check that the same round opens with six credits and the original receipt. Give one component ownership of the fact and the test has a clear place to look."
    ]
  },
  {
    cue: "Point at Source, Canonical and Publication while following the filing-portal record.",
    art: "Follow Content, Schema and Validate on the left page, then Publish on the right. Explain how a versioned package can replace the mystery while keeping the same engine.",
    say: [
      "Take C. Corgi from the filing portal. First, keep the original spelling, source and identifier. If an analyst cleans up the name for comparison, the original is still there when someone asks where the result came from.",
      "Next, map the data into a common vocabulary. A different case might call a company identifier something else. The import understands that difference and gives the game a consistent record type. Validated schemas help catch missing or malformed inputs before a round opens.",
      "Finally, publish the evidence the player should see and keep the answer key behind the evaluator. Pin the round to a case version so a later edit to the source files doesn’t quietly change yesterday’s mystery. At this point we can replace the case and keep the engine."
    ]
  },
  {
    cue: "Recall the vote on slide 2. Reveal the shared phone and email, then the conflicting fields.",
    art: "Point at The Names, then compare The Exact Rule with The Hard Negative. Finish at The Receipt in the lower right and read the engine flag.",
    say: [
      "Who picked Cipher and C. Corgi? Those records share a verified phone and email. Cipher and Cypher look similar on paper, but their contact details differ and the registry supports a separate identity. If you picked the pair with the Y, keep the hunch. The point of the comparison is to put it under pressure.",
      "This is entity resolution: working out which records refer to the same person or company. Zingg learns from labelled examples. Show it clear matches and tricky non-matches. Keep ambiguous examples marked as unsure until you can resolve them. In the game the output can be surfaced as a candidate with supporting evidence.",
      "In today’s demo we’ll use a deterministic fallback. The screen says ‘Zingg run: no’. The API records that as `actual_engine_run=false`. You can still inspect the candidate and the fields behind it. The runtime tells you which software produced what you’re seeing."
    ]
  },
  {
    cue: "Trace the three payments on the left. Then point to the registered office on the right.",
    art: "Point at The Motif on the right page and trace the shape. Contrast it with The Component on the left. Return to the slide for the three payments and the shared office.",
    say: [
      "Now change the question. A bank record says Alpha paid Beta. Another says Beta paid Gamma. The third brings us back to Alpha. The arrows tell you which way the money went. A motif is the shape you’re looking for. Here it’s a triangle with the arrows pointing round the loop.",
      "GraphFrames works with vertices and edges in Spark. Connected components can show groups that are linked. A motif can specify which arrows to look for. If I mix a payment with a shared address, the diagram may look wonderfully suspicious while telling me very little. Our bakery legitimately shares office infrastructure with Gamma.",
      "The Spark Project Improvement Proposal to bring GraphFrames into Apache Spark passed unanimously. In our Academy build, the board uses a published graph. The live demo expands that graph locally. The GraphFrames adapter in the architecture map is the route for provider-backed analysis."
    ]
  },
  {
    cue: "Compare the whole-case and focused views. Use the bakery as the starting node.",
    art: "Start at The Hairball. Move down to Expand with a Warrant and trace the single hop from the visible starting node.",
    say: [
      "Suppose I’m looking at the bakery and asking who shares its office. A graph of the whole case might contain the answer somewhere in the spaghetti. I’d like the game to show me the records linked to the clue I’m looking at.",
      "We start from visible evidence and expand a small neighbourhood. A hop is one link away. The server bounds the request so the user can read the result, and the inspector says what each link represents. Zoom and pan move the picture. The evidence has the same source whichever layout I use.",
      "That also gives us a test we can repeat. Open the bakery, expand, then collapse and restore. The same links should come back and the controls should still be clickable."
    ]
  },
  {
    cue: "Point at the starting balance. Walk through one purchase and one retry.",
    art: "Trace the budget strip along the bottom as the full design. Point at The Ledger above it and explain why today’s identity analysis is charged once.",
    say: [
      "Remember the nine credits? In today’s build, one identity analysis takes you from nine to six. You can expand the published graph without buying the planned GraphFrames analysis. In the full budget design that separate analysis would cost another three.",
      "Now imagine the server charges three, returns the answer and the network drops the response. The user retries the same command. We need six credits to stay six and the same result to come back. That’s idempotency in this game. The server recognises the original operation and uses the existing record.",
      "The history is useful to the player too. They can look back and see which question they bought, what it returned and how many credits they have left. If my dog can reconcile the till after a timeout, I’d like my application to be able to do the same."
    ]
  },
  {
    cue: "Read the player side first. Then point across to the answer key and return to the bakery example.",
    art: "Trace claim and cite evidence on the bottom strip. Stop at The Truth Wall on the right page to explain who sees the answer key.",
    say: [
      "On the left is everything the player is allowed to inspect: records, links and their own hypotheses. On the right is the answer key and the scoring rules. Put the key in the browser response and someone can solve the mystery with DevTools. Call that an alternative speedrun and you’ve still shipped a bug.",
      "In the full design the evaluator takes a frozen case file and checks the claims against protected truth. Giving the bakery a role requires evidence for that role. The shared office alone gives me a reason to look more closely. The scoring design can penalise blaming an innocent party.",
      "The current Academy screen lets us save and inspect a hypothesis. The final scoring screen belongs to the design route on our architecture diagram."
    ]
  },
  {
    cue: "Read any two rows aloud. Use the retry example for integration and refresh for the browser.",
    art: "Use The Contract and The Runners on the left, then The Limit on the right. The receipt and numbers printed here describe that article’s qualification snapshot.",
    say: [
      "The Academy gives us a fixed training case. I can run the same round tomorrow and check a specific result. If a candidate disappears, I can look for a change in the code or the fixture.",
      "A unit test can compare the same pair twice. A contract test can check the public response for fields that should stay private. An integration test can send the same paid command twice and check storage, balance and receipt together. A browser test can leave and return to the round, which also catches a surprising number of perfectly respectable buttons that happen to sit underneath something.",
      "A separate qualification run answers a different question: did this provider actually execute? A green test of the deterministic fallback tells me the fallback did its job. The runtime receipt tells me what I can report about the provider."
    ]
  },
  {
    cue: "Use the checklist as a summary. Lead with the decision you would repeat on a new project.",
    art: "Point at The Round Binding on the left and The Old Save on the right. The old round keeps the version under which the player started.",
    say: [
      "The first thing I’d do again is build one working route. Open the case, perform a real action, save it and return to it later. That tiny route makes it obvious where the state lives and where the contracts need work.",
      "Then I’d make the facts reproducible. Give cases a common vocabulary, record their version and use command identifiers to make retries safe. Keep the answer key behind the evaluator. If an adapter falls back to local behaviour, record the runtime that actually answered.",
      "One practical habit is to put those details in the receipt while you implement the action. Months later, the version and runtime are still there when someone asks why two apparently identical runs differed."
    ]
  },
  {
    cue: "Tell the overlay story first. Use a second row to contrast an interaction bug with a state bug.",
    art: "Use the warning pile on the left for the broken interaction. Use the checked notebook on the right for the repair. Return to the slide for the failure-to-fix table.",
    say: [
      "My favourite early screenshot looked great. There was one minor issue: a transparent overlay had parked itself over the controls. I had built an excellent photograph of a game.",
      "The fix started with a browser test at real viewport sizes. Click the button. Confirm the graph expands. A separate failure wiped the investigation on refresh. That one took a server-side state decision. No amount of moving the button was going to bring the round back.",
      "We also had to be precise about the fallback. A plausible result and a famous provider name on screen can give a false impression of what ran. The fix was to name the engine in the action history. Those three failures are exactly what I want you to look for in the demo."
    ]
  },
  {
    cue: "Open The Circular Collar before screen sharing. If the app stalls for more than 20 seconds, stay here and use the walkthrough.",
    art: "Use the highlighted graph path to illustrate a bounded question. Return to the slide before starting the live demo or the backup walkthrough.",
    say: [
      "Start on the board and show the nine credits. ‘Here’s the board we’ve been talking about. Let’s spend three credits and see what the evidence says about those names.’",
      "Under Compare identities, click Run identity analysis. Point to the strict observation and the candidate with conflicting fields. ‘Six credits left. The result says Zingg run: no. This is the deterministic fallback.’",
      "Expand Blue Bowl Bakery. ‘That’s one more neighbourhood from evidence the game has already published. I can inspect the address link and see what it represents.’",
      "Choose two visible records and click Record hypothesis. Point to Manual hypothesis history. ‘There’s the hunch I just recorded. The investigation now remembers it. That’s where today’s live path ends.’"
    ],
    backup: "Say ‘I’ll walk it through from the case notes.’ Point to Compare for the nine-to-six change and the fallback. Point to Expand for the bakery’s registered-office link. Point to Hypothesis and History for the saved claim. Leave the score and ending on the design side of the map."
  },
  {
    cue: "Close the case first. Then point to the three projects and finish on the audience question.",
    art: "Use Decisions That Aged Well on the left and What We Did Not Build on the right. Return to the slide to show the three project links.",
    say: [
      "At the start I asked which pair of records you’d spend your credits on. We ended up with a better reason to link Cipher and C. Corgi, and better evidence for leaving Cypher alone. We also saw why you can follow a genuine payment cycle without dragging a bakery into it.",
      "Today the Academy can take us from a clue to a saved hypothesis and a receipt. The final scoring screen is still ahead. The useful result so far is that we can repeat the investigation and explain where the answers came from.",
      "If you want to follow the other projects, Synthetic Data Agent explores how to make useful synthetic data. Ronin is my open-source Data and AI platform project, including runtime diagnostics. Angelic Articles is where I write up the experiments and the mistakes.",
      "Next time a graph points at somebody, ask what the edge actually says. And if it points at a bakery, at least buy something before you start the interrogation. Thank you."
    ]
  }
];
