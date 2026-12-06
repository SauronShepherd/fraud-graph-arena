"""Generate the complete, case-authored FGA-16 comic scripts and panel assets."""

from __future__ import annotations

import argparse
import json
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


ROOT = Path(__file__).resolve().parents[1]
CASE_ROOT = ROOT / "case-packages"
SOURCE_ROOT = ROOT / "apps" / "web" / "public" / "assets" / "legacy" / "cases"
TARGET_ROOT = SOURCE_ROOT / "fga16"
MUSIC_URL = "/assets/legacy/audio/legacy-navigation-theme.mp3"


@dataclass(frozen=True, slots=True)
class PanelSpec:
    source: str
    caption: str
    detective: str
    partner: str
    style: str = "speech"


@dataclass(frozen=True, slots=True)
class CaseSpec:
    package_slug: str
    case_id: str
    code: str
    title: str
    opening: tuple[PanelSpec, ...]
    closing: dict[str, tuple[PanelSpec, ...]]


def p(source: str, caption: str, detective: str, partner: str, style: str = "speech") -> PanelSpec:
    return PanelSpec(source, caption, detective, partner, style)


CASES: tuple[CaseSpec, ...] = (
    CaseSpec(
        "academy-001", "ACADEMY_001", "T0", "The Empty Evidence Board",
        (
            p("ENV-CLOSURE-ROOM.png", "The Academy door opens on The Empty Evidence Board.", "A clean board is not an empty lesson.", "Then we begin with what is visible."),
            p("ENV-NEON-TRADING.png", "The first room has no culprit, only a clock and a few honest questions.", "The case starts before the suspicion.", "Good. That keeps the first leap on a short leash."),
            p("ENV-OVERSEAS-PORT.png", "A map can invite a story before the records have earned one.", "Connections are evidence, not guilt.", "And a dog with a magnifying glass is still not a judge."),
            p("ENV-CLOSURE-ROOM.png", "The empty board waits for its first careful investigator.", "Assignment accepted. We learn the rules before we chase the shadow.", "The Academy is open. Try not to accuse the furniture."),
        ),
        {
            "EXCELLENT": (
                p("ENV-CLOSURE-ROOM.png", "The first lesson closes with a bounded conclusion.", "The board stayed honest because the claim stayed inside the evidence.", "That is a clean start, detective."),
                p("ENV-OVERSEAS-PORT.png", "The map remains a map, not a verdict.", "We separated a useful lead from a convenient villain.", "The innocent actors keep their names."),
                p("ENV-CLOSURE-ROOM.png", "The Academy stamps the first receipt.", "Case closed. The next question is ready.", "File it under: progress without fireworks."),
            ),
            "PARTIAL": (
                p("ENV-CLOSURE-ROOM.png", "The lesson found a direction and left one edge unresolved.", "A useful lead is not the same as a finished claim.", "At least the uncertainty is still visible."),
                p("ENV-LONELY-APARTMENT.png", "The board keeps the unanswered question in the light.", "We stop where the records stop.", "That is restraint, not failure."),
                p("ENV-CLOSURE-ROOM.png", "The file waits for a second pass.", "The Academy is patient.", "The chair is less patient, but it has no vote."),
            ),
            "FAILED": (
                p("ENV-CLOSURE-ROOM.png", "The first conclusion was too large for the evidence.", "A neat story is not a connected trail.", "Then we return to the first record."),
                p("ENV-NEON-TRADING.png", "The board rejects the shortcut and preserves the clues.", "No innocent actor gets promoted to culprit by impatience.", "The rules were written for exactly this moment."),
                p("ENV-CLOSURE-ROOM.png", "The Academy leaves the case open.", "Start again. Keep the evidence. Change the question.", "No rewrite. One more careful pass."),
            ),
        },
    ),
    CaseSpec(
        "academy-t01", "ACADEMY_T01", "T1", "The Empty Bowl",
        (
            p("T1_OPEN_1.png", "The Empty Bowl begins with a register that comes up short.", "One hundred and twenty is missing from the total.", "Missing from which total, and according to which record?"),
            p("ENV-CLOSURE-ROOM.png", "The discrepancy sits between two ledgers and refuses to explain itself.", "A gap is a lead, not a confession.", "Then we follow the number before we follow a name."),
            p("ENV-NEON-TRADING.png", "The same figure appears in a different column after the clock moves.", "Chronology changes what a balance means.", "The bowl is empty. The trail is not."),
            p("T1_OPEN_1.png", "The Academy assigns the first reconciliation case.", "We will count twice and accuse once—if the records allow it.", "The safest suspect is still the unsupported conclusion."),
        ),
        {
            "EXCELLENT": (
                p("T1_CLOSE_1.png", "The missing amount is reconciled without inventing a culprit.", "The supported claim names the discrepancy and its path.", "The ledger can breathe again."),
                p("ENV-OVERSEAS-PORT.png", "The records separate movement from responsibility.", "The number travelled; the evidence tells us who authorised what.", "That distinction keeps the innocent in frame."),
                p("ENV-CLOSURE-ROOM.png", "The first Academy receipt is stamped.", "The bowl is accounted for. The question stays honest.", "A small case with a proper ending."),
            ),
            "PARTIAL": (
                p("T1_CLOSE_1.png", "The discrepancy is located, but one transfer remains unresolved.", "We found the edge of the trail.", "Do not paint the missing part with confidence."),
                p("ENV-LONELY-APARTMENT.png", "The file records a useful direction and an open balance.", "The evidence supports review, not a final accusation.", "A good ledger knows when to leave a blank."),
                p("ENV-CLOSURE-ROOM.png", "The bowl waits for the next reconciliation.", "Partial is still a result when it is precise.", "The number will still be there tomorrow."),
            ),
            "FAILED": (
                p("T1_CLOSE_1.png", "The first total was trusted too quickly.", "The board rejects a conclusion built on one column.", "Then we read the neighbouring records."),
                p("ENV-NEON-TRADING.png", "The missing amount becomes a shortcut to the wrong actor.", "A discrepancy is not a verdict about proximity.", "The Academy marks the leap in red—not the dog."),
                p("ENV-CLOSURE-ROOM.png", "The lesson returns to the empty bowl.", "Start with the number. Follow it all the way.", "No crumbs, no shortcuts."),
            ),
        },
    ),
    CaseSpec(
        "academy-t02", "ACADEMY_T02", "T2", "The Obvious Biscuit Thief",
        (
            p("T2_OPEN_1.png", "The Obvious Biscuit Thief begins with one tempting connection.", "The address matches. That is all we know.", "Then do not let the map write the confession."),
            p("ENV-CLOSURE-ROOM.png", "A shared address puts two records in the same room and nowhere else.", "Co-location is a question.", "And the answer needs a second evidence family."),
            p("ENV-NEON-TRADING.png", "The obvious suspect has a perfectly ordinary reason to be nearby.", "A graph can be right about the edge and wrong about the story.", "That is why we inspect the edge."),
            p("T2_OPEN_1.png", "The Academy assigns a case about coincidence with good posture.", "We will test the link before we spend a conclusion.", "The biscuit thief may be a biscuit-shaped problem."),
        ),
        {
            "EXCELLENT": (
                p("T2_CLOSE_1.png", "The supported relationship survives the second question.", "The connection is real; the accusation is narrower.", "That is the difference between nearby and responsible."),
                p("ENV-OVERSEAS-PORT.png", "The false positive is left on the board as a legitimate alternative.", "We did not erase the innocent comparator.", "A clean case file keeps its alternatives."),
                p("ENV-CLOSURE-ROOM.png", "The Academy stamps the connection lesson.", "The obvious thief was not the obvious answer.", "A satisfying ending, and no stolen biscuits."),
            ),
            "PARTIAL": (
                p("T2_CLOSE_1.png", "The connection is useful, but the identity claim is unfinished.", "The edge points somewhere. It does not settle who.", "Leave the candidate where review can find it."),
                p("ENV-LONELY-APARTMENT.png", "The board keeps the ordinary explanation alive.", "A good investigator can carry two hypotheses.", "Even when one of them is less entertaining."),
                p("ENV-CLOSURE-ROOM.png", "The lesson closes without forcing the last step.", "Partial means the evidence still has room to work.", "The biscuits remain unconvicted."),
            ),
            "FAILED": (
                p("T2_CLOSE_1.png", "The obvious connection becomes an unsupported verdict.", "The shared address did not prove control.", "The map is not a courtroom."),
                p("ENV-NEON-TRADING.png", "The false positive inherits the whole story.", "We accused proximity because it was easier than reading the record.", "Then the record gets its turn."),
                p("ENV-CLOSURE-ROOM.png", "The case remains open for a more careful comparison.", "Remove the accusation. Keep the link.", "That is how the Academy teaches."),
            ),
        },
    ),
    CaseSpec(
        "academy-t03", "ACADEMY_T03", "T3", "Two Collars, One Dog",
        (
            p("T3_OPEN_1.png", "Two Collars, One Dog begins with timestamps that disagree.", "The event happened once. The records remember it twice.", "Then chronology is our first witness."),
            p("ENV-OFFSHORE-ARCHIVE.png", "A time-zone conversion makes a clean sequence look like a contradiction.", "Normalization is not cosmetic.", "It decides which question arrives first."),
            p("ENV-NEON-TRADING.png", "The same account appears before and after the supposed action.", "A clock can create a false lead without lying.", "The records need a common frame."),
            p("T3_OPEN_1.png", "The Academy assigns the timeline case.", "We will repair the clock before we repair the story.", "Good. Even detectives need a time zone."),
        ),
        {
            "EXCELLENT": (
                p("T3_CLOSE_1.png", "The normalized timeline makes the query reproducible.", "The records agree once the clock is honest.", "A rare victory for paperwork."),
                p("ENV-OFFSHORE-ARCHIVE.png", "The apparent contradiction becomes a bounded sequence.", "We can say what happened first without pretending to know why.", "That is enough for the next question."),
                p("ENV-CLOSURE-ROOM.png", "The Academy closes the timeline file.", "The query holds. The conclusion stays inside it.", "Stamp it before the clocks change again."),
            ),
            "PARTIAL": (
                p("T3_CLOSE_1.png", "The clock is mostly repaired, but one record still resists.", "The direction is useful; the chronology is not complete.", "Leave the disputed timestamp visible."),
                p("ENV-LONELY-APARTMENT.png", "The board refuses to turn a time-zone gap into intent.", "Uncertainty belongs in the report.", "It also belongs in the next query."),
                p("ENV-CLOSURE-ROOM.png", "The timeline waits for one more source record.", "Partial, but reproducible.", "That is a respectable stopping point."),
            ),
            "FAILED": (
                p("T3_CLOSE_1.png", "The unnormalized clock sends the investigation down the wrong corridor.", "A timestamp is not a motive.", "And a contradiction is not permission to guess."),
                p("ENV-NEON-TRADING.png", "The dog is accused because the calendar was not.", "We need one time standard before we need one suspect.", "Back to the query desk."),
                p("ENV-CLOSURE-ROOM.png", "The case remains open under the correct time zone.", "Preserve the records. Rebuild the sequence.", "The clock has been warned."),
            ),
        },
    ),
    CaseSpec(
        "adult-bone-ledger", "BONE_LEDGER", "A1", "The Bone Ledger",
        (
            p("A1-OPEN-01.png", "The Bone Ledger opens with polished books and a liability that refuses to sit still.", "The numbers are tidy. The ownership is not.", "Then we read the structure behind the page."),
            p("A1-OPEN-02.png", "A special-purpose entity appears to carry the risk at arm's length.", "Distance on paper is not independence in fact.", "Show me the approvals, the benefit and the control."),
            p("A1-OPEN-03.png", "The boardroom has signatures, but signatures are not the whole ledger.", "A transaction can be authorised and still hide its economic centre.", "That is where the bones usually rattle."),
            p("A1-OPEN-04.png", "The case accepts an investigation into where the risk went.", "We follow the liability until the paperwork stops pretending.", "No red nodes. Just records."),
        ),
        {
            "EXCELLENT": (
                p("A1-CLEAN-01.png", "The ledger's supported mechanism survives the independent records.", "Control and custody separate cleanly.", "The books can be tidy without being innocent."),
                p("A1-CLEAN-02.png", "The related-party structure explains the movement without naming everyone nearby.", "The claim is about the mechanism, not the room full of professionals.", "That boundary is the point."),
                p("A1-CLEAN-03.png", "The final receipt says where the liability went and where the evidence stops.", "Case closed. No accounting ghost promoted to culprit.", "File the bones under controlled inference."),
            ),
            "PARTIAL": (
                p("A1-PARTIAL-01.png", "The structure is visible, but one beneficial-control edge remains open.", "We have a strong pattern, not a complete owner map.", "Keep the unresolved edge explicit."),
                p("A1-PARTIAL-02.png", "The ledger supports review of the transaction family.", "It does not support every conclusion the first graph suggested.", "A good report can be smaller than its diagram."),
                p("A1-PARTIAL-03.png", "The file closes with a bounded question for the next pass.", "Partial is safer than a polished falsehood.", "The ledger will keep its secrets for now."),
            ),
            "FAILED": (
                p("A1-COLD-01.png", "The first account of the ledger treated paperwork as proof of independence.", "A signed document is evidence of a signature.", "Not a certificate of innocence."),
                p("A1-COLD-02.png", "The unsupported accusation spreads across the board.", "We named proximity instead of control.", "Then the board gets a correction, not a scapegoat."),
                p("A1-COLD-03.png", "The ledger returns to the archive with its evidence intact.", "Start with the liability. Follow the benefit.", "The bones are patient."),
            ),
        },
    ),
    CaseSpec(
        "adult-downline", "DOWNLINE", "A2", "The Downline",
        (
            p("A2-OPEN-01.png", "The Downline arrives wearing the smile of a legitimate product network.", "A busy network is not yet a pyramid.", "Then we find out what the rewards actually follow."),
            p("A2-OPEN-02.png", "The product is visible. The recruitment ladder is louder.", "Sales, referrals and bonuses need separate columns.", "Every dog in the downline gets a role, not a verdict."),
            p("A2-OPEN-03.png", "A participant can lose money and still recruit somebody else.", "Mixed roles are not a contradiction.", "They are the part the easy story leaves out."),
            p("A2-OPEN-04.png", "The case accepts an investigation into who benefits from the ladder.", "We follow the incentives before we call the structure a crime.", "Good. The bark should come after the evidence."),
        ),
        {
            "EXCELLENT": (
                p("A2-CLEAN-01.png", "The supported recruitment pattern separates from ordinary retail activity.", "The downline is mapped by incentive, not by noise.", "That is a useful kind of restraint."),
                p("A2-CLEAN-02.png", "The receipt keeps exploited participants distinct from the operators who benefit.", "Participation and control are different claims.", "The file remembers both."),
                p("A2-CLEAN-03.png", "The case closes with a mechanism that can stand without accusing everyone below it.", "The downline is understood.", "And nobody gets convicted for having a referral code."),
            ),
            "PARTIAL": (
                p("A2-PARTIAL-01.png", "Recruitment is visible, but the product-side comparison remains incomplete.", "The pattern is credible and still needs a clean baseline.", "No baseline, no final claim."),
                p("A2-PARTIAL-02.png", "The board keeps participants, beneficiaries and bystanders in separate roles.", "A crowded network needs careful nouns.", "The right noun can save a victim from the wrong ending."),
                p("A2-PARTIAL-03.png", "The downline closes with one question left on the board.", "Partial, documented and ready for review.", "That is better than a dramatic shortcut."),
            ),
            "FAILED": (
                p("A2-COLD-01.png", "The first reading treated every recruiter as the same actor.", "Activity is not control.", "And loss does not turn a victim into the principal."),
                p("A2-COLD-02.png", "The network becomes a verdict because it is visually persuasive.", "The graph is doing too much moral work.", "Take that job away from the graph."),
                p("A2-COLD-03.png", "The case goes cold without deleting the recruitment evidence.", "Start again with roles, incentives and benefit.", "The downline can wait."),
            ),
        },
    ),
    CaseSpec(
        "adult-phantom-vet", "PHANTOM_VET", "A3", "The Phantom Vet",
        (
            p("A3-OPEN-01.png", "The Phantom Vet begins with claims that look ordinary on paper.", "A provider credential opens a door. It does not prove a visit.", "Then we compare care, billing and identity."),
            p("A3-OPEN-02.png", "The clinic exists in one record and disappears in another.", "The address is real. The service still needs a witness.", "Paperwork can be present without care being present."),
            p("A3-OPEN-03.png", "A patient record travels farther than the patient ever did.", "Movement of data is not proof of consent or control.", "Keep harm and custody in separate boxes."),
            p("A3-OPEN-04.png", "The case accepts a review of the claim, the provider and the payment.", "We investigate the gap between a service and its invoice.", "The clinic gets no supernatural exemption."),
        ),
        {
            "EXCELLENT": (
                p("A3-CLEAN-01.png", "The supported provider pattern is documented without sweeping in every connected actor.", "The claim is about false service evidence, not visual proximity.", "That distinction protects real providers and patients."),
                p("A3-CLEAN-02.png", "The records separate credential, custody, authorisation and benefit.", "The phantom is the gap between the claim and the service.", "A gap can be proven without inventing a monster."),
                p("A3-CLEAN-03.png", "The clinic file closes with a defensible evidence route.", "The receipt names what the records carry.", "And leaves the rest in the waiting room."),
            ),
            "PARTIAL": (
                p("A3-PARTIAL-01.png", "The claim pattern is strong, but the provider-control link remains open.", "The clinic is suspicious. The role assignment is not finished.", "Suspicion is allowed to be incomplete."),
                p("A3-PARTIAL-02.png", "The board keeps the patient, provider and processor roles distinct.", "A payment route cannot do every job in the story.", "Good. Nobody gets blamed for receiving a timestamp."),
                p("A3-PARTIAL-02.png", "The file pauses with the service gap still visible.", "Partial is the honest clinical note.", "The next record may be the one that speaks."),
            ),
            "FAILED": (
                p("A3-PARTIAL-01.png", "The first conclusion treated the busiest provider as the controller.", "Volume is not authorship.", "The clinic needs roles, not a popularity contest."),
                p("A3-PARTIAL-02.png", "The evidence is returned to the claim that started the file.", "We separate billing from care before we name responsibility.", "That is the only safe shortcut."),
                p("ENV-CLOSURE-ROOM.png", "The phantom file remains open.", "Preserve the record. Remove the unsupported leap.", "The waiting room is still waiting."),
            ),
        },
    ),
    CaseSpec(
        "adult-golden-hydrant", "GOLDEN_HYDRANT", "A4", "The Golden Hydrant",
        (
            p("ENV-NEON-TRADING.png", "The Golden Hydrant contract arrives with a bid that shines too brightly.", "Competition is visible. Independence is not yet proven.", "Then we compare the bids, amendments and payments."),
            p("ENV-CLOSURE-ROOM.png", "The procurement office has three vendors and one unusually comfortable winner.", "A preferred vendor is a lead, not a conviction.", "Good. The invoices still have to talk."),
            p("ENV-OVERSEAS-PORT.png", "Subcontractors and gifts move beyond the award itself.", "The contract is the centre of the map, not the whole map.", "Follow the benefit without punishing the plumbing."),
            p("ENV-OFFSHORE-ARCHIVE.png", "The case accepts a review of steering, competition and kickbacks.", "We will say who did what only when the evidence can carry it.", "The hydrant can wait for a proper inspection."),
        ),
        {
            "EXCELLENT": (
                p("ENV-CLOSURE-ROOM.png", "The supported procurement mechanism separates from ordinary vendor proximity.", "The award was steered through evidence, not colour.", "That is a contract worth filing."),
                p("ENV-OVERSEAS-PORT.png", "The money trail explains benefit without accusing every subcontractor.", "Control, custody and performance remain separate.", "The network keeps its legitimate edges."),
                p("ENV-CLOSURE-ROOM.png", "The golden contract closes with a bounded receipt.", "The shine came from the mechanism.", "Not from the dog who happened to be nearby."),
            ),
            "PARTIAL": (
                p("ENV-CLOSURE-ROOM.png", "The bid pattern is credible, but the benefit route has one open link.", "We can support steering. We cannot fill the missing invoice.", "Leave it open and keep digging."),
                p("ENV-LONELY-APARTMENT.png", "The board preserves legitimate vendors as comparators.", "Competition requires a baseline, not a hunch.", "A clean comparator is a stubborn witness."),
                p("ENV-CLOSURE-ROOM.png", "The contract closes with a precise next question.", "Partial, but no larger than the evidence.", "The hydrant remains golden and unresolved."),
            ),
            "FAILED": (
                p("ENV-CLOSURE-ROOM.png", "The first conclusion treated every vendor in the award as a conspirator.", "Procurement proximity is not steering.", "The contract deserves better nouns."),
                p("ENV-NEON-TRADING.png", "The graph's density overwhelms the bid evidence.", "A busy network is not a guilty network.", "Then we return to the bids themselves."),
                p("ENV-OFFSHORE-ARCHIVE.png", "The case goes cold without deleting the tender history.", "Start with competition, authorisation and benefit.", "No golden shortcuts."),
            ),
        },
    ),
    CaseSpec(
        "puppy-maddog", "MADDOG", "P1", "The Maddogg Investment Kennel",
        (
            p("P1-OPEN-01.png", "The Maddogg Investment Kennel opens with returns smooth enough to make doubt impolite.", "The promise is polished. The deposits are the evidence.", "Then we follow the money behind the confidence."),
            p("P1-OPEN-02.png", "A trusted name turns a private recommendation into a financial route.", "Reputation explains belief. It does not prove performance.", "The kennel has a social door and an accounting door."),
            p("P1-OPEN-03.png", "New money appears where old returns were expected.", "A steady result can be a signal when the market never breathes.", "No graph magic. Just compare the records."),
            p("P1-OPEN-04.png", "The case accepts an investigation into deposits, promises and fabricated certainty.", "We will not confuse victims with operators.", "Good. The file has enough tragedy without extra accusations."),
        ),
        {
            "EXCELLENT": (
                p("P1-CLEAN-01.png", "The deposit pattern supports a bounded Ponzi mechanism.", "The confidence story and the money route agree.", "A famous name finally meets an ordinary ledger."),
                p("P1-CLEAN-02.png", "The receipt separates affinity, control and harm.", "The people who trusted the kennel are not the kennel's authors.", "That distinction is part of the solution."),
                p("P1-CLEAN-03.png", "The file closes with the promise stripped of its polish.", "Case closed. The returns were never the proof.", "Stamp it before the next referral arrives."),
            ),
            "PARTIAL": (
                p("P1-PARTIAL-01.png", "The pattern is recognisable, but the deposit route has a wet edge.", "We can see the promise and the recycling. One link remains unproved.", "Do not let reputation dry it for us."),
                p("P1-PARTIAL-02.png", "The board keeps victims and beneficiaries in separate roles.", "Trust is part of the mechanism, not evidence of control.", "That is the harder kindness."),
                p("P1-PARTIAL-03.png", "The kennel remains open with a clean next question.", "Partial, documented and free of borrowed certainty.", "The returns can wait."),
            ),
            "FAILED": (
                p("P1-COLD-01.png", "The smooth returns become a shortcut to accusing everyone in the circle.", "Affinity explains access, not responsibility.", "The kennel has more victims than principals."),
                p("P1-COLD-02.png", "The graph mistakes social trust for financial control.", "A respected name is not a magic evidentiary field.", "The records need another reading."),
                p("P1-COLD-03.png", "The file goes cold while the deposits remain preserved.", "Start with cash movement and role evidence.", "No one gets a clean alibi from a clean suit."),
            ),
        },
    ),
    CaseSpec(
        "puppy-ceo-barked-twice", "CEO_BARKED_TWICE", "P2", "The CEO Who Barked Twice",
        (
            p("P2-OPEN-01.png", "The CEO Who Barked Twice begins with a voice that sounds almost right.", "Authority has been copied. The invoice has not been verified.", "Then the mailbox becomes a crime scene."),
            p("P2-OPEN-02.png", "The request arrives from a leader-shaped address with a deadline attached.", "Urgency is cheap authority.", "And a changed bank account is expensive punctuation."),
            p("P2-OPEN-03.png", "A lawyer, a vendor and an executive appear in one thread.", "The thread is real. The voice may not be.", "Identity is a claim requiring independent evidence."),
            p("P2-OPEN-04.png", "The case accepts an investigation into impersonation, authorisation and destination.", "We will not accuse the employee who was placed inside a false frame.", "Good. The second bark may be the fraudster's."),
        ),
        {
            "EXCELLENT": (
                p("P2-CLEAN-01.png", "The duplicated voice separates from the real approval chain.", "The altered destination is supported by the message and the transfer.", "The dog who clicked is not automatically the dog who planned it."),
                p("P2-CLEAN-02.png", "The invoice trail explains the mechanism without expanding the accusation.", "We found impersonation, not a licence to blame the whole office.", "That is how a clean receipt sounds."),
                p("P2-CLEAN-03.png", "The CEO file closes with authority restored to evidence.", "Case closed. One voice was doing too much barking.", "The mailbox gets a lock and a biscuit."),
            ),
            "PARTIAL": (
                p("P2-CLEAN-01.png", "The impersonation is clear, but the destination chain has one open link.", "The voice is a supported lead. The beneficiary needs more evidence.", "Leave the last transfer unclaimed."),
                p("P2-CLEAN-02.png", "The board keeps the employee's legitimate role visible.", "A false instruction can travel through a real decision.", "The distinction matters to the receipt."),
                p("P2-CLEAN-03.png", "The case pauses with the invoice trail preserved.", "Partial, and narrower than the first suspicion.", "The second bark is still on the recording."),
            ),
            "FAILED": (
                p("P2-CLEAN-01.png", "The first conclusion blamed the nearest employee for the forged instruction.", "Access is not authorship.", "The mailbox deserves an independent check."),
                p("P2-CLEAN-02.png", "The visible authority of the message overwhelms the payment evidence.", "A familiar name can still be a false identity.", "Read the destination, not the signature alone."),
                p("P2-CLEAN-03.png", "The file goes cold without rewriting the invoice history.", "Start again with identity, approval and destination.", "The CEO can bark twice. The evidence should not."),
            ),
        },
    ),
    CaseSpec(
        "puppy-biscuit-relief", "BISCUIT_RELIEF", "P3", "Biscuit Relief",
        (
            p("P3-BUDGET-01.png", "Biscuit Relief opens with a crisis, a photograph and a payment link.", "Urgency is not proof of a charity.", "Then we help the cause by checking the route."),
            p("P3-BUDGET-02.png", "A familiar name appears beside a new account.", "A borrowed identity can look generous from a distance.", "We verify the organisation before we judge the volunteer."),
            p("P3-BUDGET-03.png", "The fundraiser asks for speed and treats questions as cruelty.", "Pressure is part of the mechanism.", "And sympathy is not an evidence class."),
            p("P3-PARTIAL-01.png", "The case accepts a review of charity identity, processor and beneficiary.", "We protect donors and volunteers from the shortcut story.", "The biscuit tin stays on the table until the receipt is clean."),
        ),
        {
            "EXCELLENT": (
                p("P3-PARTIAL-01.png", "The false appeal separates from the legitimate relief infrastructure.", "The mechanism is supported without turning concern into guilt.", "That is a useful kind of mercy."),
                p("P3-PARTIAL-02.png", "The receipt keeps the volunteer, donor and beneficiary roles distinct.", "A person can amplify a lie without controlling it.", "The file remembers the difference."),
                p("P3-PARTIAL-03.png", "The relief case closes with the payment route bounded.", "The story asked for trust. The records asked for patience.", "Patience wins this round."),
            ),
            "PARTIAL": (
                p("P3-PARTIAL-01.png", "The false appeal is likely, but the processor's role remains open.", "The crisis is real. The account still needs verification.", "Do not punish the infrastructure for being reusable."),
                p("P3-PARTIAL-02.png", "The board keeps the volunteer's intentions separate from the fraud mechanism.", "A bad link can travel through a good motive.", "That is why we keep the donor in frame."),
                p("P3-PARTIAL-03.png", "The case pauses with a clean next question.", "Partial is safer than turning compassion into a verdict.", "The biscuits are not evidence of control."),
            ),
            "FAILED": (
                p("P3-COLD-01.png", "The first conclusion treated every fundraiser as the same actor.", "Urgency is not identity.", "And a donor is not a detective by accident."),
                p("P3-COLD-02.png", "The emotional story overwhelms the payment records.", "Sympathy can open the file. It cannot close it.", "Read the account before the caption."),
                p("P3-COLD-03.png", "The relief file goes cold without mocking the people who wanted to help.", "Start again with identity, payment and role.", "The tin stays open to honest questions."),
            ),
        },
    ),
    CaseSpec(
        "senior-crypto-kennel-long-con", "CRYPTO_KENNEL_LONG_CON", "S1", "The Crypto Kennel Long Con",
        (
            p("ENV-NEON-TRADING.png", "The Crypto Kennel Long Con begins with a balance that smiles back.", "The screen shows profit. The wallet shows a question.", "Then we test whether the investment exists outside the pixels."),
            p("ENV-OFFSHORE-ARCHIVE.png", "A friendly voice moves the victim from conversation to platform.", "Grooming is part of the transaction.", "The first transfer is rarely the whole story."),
            p("ENV-OVERSEAS-PORT.png", "Withdrawal becomes a fee, then a tax, then another promise.", "A fabricated balance can keep asking for real money.", "Follow the route without blaming the person who was groomed."),
            p("ENV-CLOSURE-ROOM.png", "The case accepts a review of platform, wallet, persona and beneficiary.", "We investigate the long con one promise at a time.", "The pixels can wait for a ledger."),
        ),
        {
            "EXCELLENT": (
                p("ENV-CLOSURE-ROOM.png", "The false platform and staged withdrawal route are supported.", "The balance was a promise, not a balance in the world.", "That is the whole trick in one sentence."),
                p("ENV-OFFSHORE-ARCHIVE.png", "The receipt separates the groomed victim from the operators moving the proceeds.", "Trust explains the route. It does not assign control to the victim.", "A careful ending keeps that distinction alive."),
                p("ENV-CLOSURE-ROOM.png", "The long con closes without treating crypto as the culprit.", "Case closed. The mechanism was confidence wearing a dashboard.", "The dashboard gets archived."),
            ),
            "PARTIAL": (
                p("ENV-CLOSURE-ROOM.png", "The fake balance is supported, but one wallet handoff remains unresolved.", "The platform is a strong lead. The beneficiary needs another record.", "Leave the wallet edge open."),
                p("ENV-LONELY-APARTMENT.png", "The board preserves the victim's role as harm and exposure.", "A person can move money under pressure without controlling the network.", "That is not a footnote."),
                p("ENV-CLOSURE-ROOM.png", "The case pauses with the withdrawal story bounded.", "Partial, precise and still useful.", "The pixels can keep lying. We will not."),
            ),
            "FAILED": (
                p("ENV-CLOSURE-ROOM.png", "The screen's promise becomes the conclusion.", "A displayed gain is not evidence of a real asset.", "The dashboard is a witness with a vested interest."),
                p("ENV-NEON-TRADING.png", "The victim is treated as the operator because the money passed through them.", "Movement is not control.", "That is the first role error to remove."),
                p("ENV-OFFSHORE-ARCHIVE.png", "The long con goes cold while the platform evidence remains.", "Start again with grooming, platform and wallet custody.", "No one gets blamed for being promised a miracle."),
            ),
        },
    ),
    CaseSpec(
        "senior-love-leashes-offshore", "LOVE_LEASHES_OFFSHORE", "S2", "Love Leashes Offshore",
        (
            p("ENV-OFFSHORE-ARCHIVE.png", "Love Leashes Offshore opens with a profile, a promise and a distant account.", "The relationship is real to the victim. The persona may not be.", "Then we separate trust from control."),
            p("ENV-LONELY-APARTMENT.png", "A crisis arrives after weeks of careful attention.", "The request is emotional, but the route is financial.", "Follow both without making loneliness the punchline."),
            p("ENV-OVERSEAS-PORT.png", "A mule, a forwarder and a beneficiary occupy different points on the same path.", "Receiving funds is not the same as designing the scheme.", "The roles need their own evidence."),
            p("ENV-CLOSURE-ROOM.png", "The case accepts a review of persona, pressure, movement and benefit.", "We investigate how trust became a transfer.", "And we leave the victim human in every panel."),
        ),
        {
            "EXCELLENT": (
                p("ENV-OVERSEAS-PORT.png", "The relationship mechanism and offshore transfer route are supported.", "The file distinguishes controller, mule and victim.", "That is the humane conclusion and the accurate one."),
                p("ENV-OFFSHORE-ARCHIVE.png", "The evidence shows movement without making every intermediary the principal.", "Benefit, custody and pressure do not collapse into one role.", "The map can remain complicated."),
                p("ENV-CLOSURE-ROOM.png", "The offshore story closes with the harm and the mechanism both visible.", "Case closed. Loneliness was exploited, not mocked.", "File it carefully."),
            ),
            "PARTIAL": (
                p("ENV-CLOSURE-ROOM.png", "The persona and payment route are credible, but one intermediary remains unresolved.", "The story is supported. The role map is not complete.", "Keep the uncertainty attached to the right dog."),
                p("ENV-LONELY-APARTMENT.png", "The board keeps pressure and participation separate.", "A victim can become a route without becoming the architect.", "That distinction is the case."),
                p("ENV-CLOSURE-ROOM.png", "The file pauses with one honest next question.", "Partial is better than a cruel shortcut.", "The rain can wait outside."),
            ),
            "FAILED": (
                p("ENV-CLOSURE-ROOM.png", "The first conclusion mistakes the receiving account for the controller.", "A route is not an author.", "The relationship file needs a wider frame."),
                p("ENV-NEON-TRADING.png", "The emotional story is used to convict the wrong participant.", "Victim and intermediary are not synonyms.", "The board owes them separate roles."),
                p("ENV-LONELY-APARTMENT.png", "The case goes cold without turning vulnerability into a joke.", "Start again with persona, pressure and benefit.", "The file stays human."),
            ),
        },
    ),
    CaseSpec(
        "senior-panama-pawpers", "PANAMA_PAWPERS", "S3", "The Panama Pawpers",
        (
            p("ENV-OVERSEAS-PORT.png", "The Panama Pawpers opens with a company, a nominee and a map too large for one conclusion.", "Offshore presence is a lead, not a verdict.", "Then we build the ownership chain carefully."),
            p("ENV-OFFSHORE-ARCHIVE.png", "Repeated addresses make the records look closer than the people may be.", "Association is visible. Control needs more.", "The archive has plenty of false certainty."),
            p("ENV-CLOSURE-ROOM.png", "A professional intermediary appears beside a structure that may be legitimate or abusive.", "The role is not the crime.", "Good. The case needs the missing economic link."),
            p("ENV-NEON-TRADING.png", "The case accepts a review of nominee ownership, chronology and benefit.", "We will keep the map larger than the accusation.", "That is how the Pawpers avoid becoming a witch hunt."),
        ),
        {
            "EXCELLENT": (
                p("ENV-CLOSURE-ROOM.png", "The supported ownership mechanism separates from the names the records cannot establish.", "The chain is legible without making offshore a synonym for crime.", "A careful map is still a map."),
                p("ENV-OFFSHORE-ARCHIVE.png", "Repeated addresses become leads, not verdicts.", "The evidence supports control only where the records meet.", "That is smaller than the island of suspicion."),
                p("ENV-CLOSURE-ROOM.png", "The Panama file closes with its conclusion deliberately bounded.", "Case closed. The map stays larger than the claim.", "No paw prints on the innocent."),
            ),
            "PARTIAL": (
                p("ENV-CLOSURE-ROOM.png", "The ownership chain is plausible, but chronology leaves one open link.", "The records show association and a useful next question.", "Do not fill the missing year with a hunch."),
                p("ENV-OFFSHORE-ARCHIVE.png", "The professional intermediary remains a legitimate comparator.", "Being in the structure is not the same as controlling it.", "The archive keeps both possibilities visible."),
                p("ENV-CLOSURE-ROOM.png", "The case pauses with the offshore evidence intact.", "Partial, and safer than a larger story.", "The map will still be there."),
            ),
            "FAILED": (
                p("ENV-CLOSURE-ROOM.png", "The first conclusion turns jurisdiction into culpability.", "A place cannot carry a verdict by itself.", "The records deserve a more exact accusation."),
                p("ENV-NEON-TRADING.png", "The graph convicts the professional nearest to the shell company.", "Proximity is not control.", "That shortcut has already harmed enough files."),
                p("ENV-OFFSHORE-ARCHIVE.png", "The Pawpers file goes cold without shrinking the evidence.", "Start again with ownership, chronology and benefit.", "The map stays open."),
            ),
        },
    ),
)


def _bubble(panel: PanelSpec, panel_id: str, speaker: str, text: str, *, appear: int, x: int, y: int, w: int, h: int, origin_x: int, origin_y: int) -> dict[str, Any]:
    return {
        "id": f"{panel_id.lower()}-{speaker.lower()}",
        "speaker": speaker,
        "text": text,
        "appear_ms": appear,
        "visible_ms": 2600,
        "position": {"x": x, "y": y, "w": w, "h": h},
        "origin": {"x": origin_x, "y": origin_y},
        "style": panel.style,
        "typewriter": {"chars_per_second": 38 if speaker == "DETECTIVE" else 34, "cursor": True},
        "voice": {"enabled": True, "language": "en-US", "rate": 0.96 if speaker == "DETECTIVE" else 1.02, "pitch": 0.88 if speaker == "DETECTIVE" else 1.08},
    }


def _panel(case: CaseSpec, kind: str, variant: str | None, index: int, spec: PanelSpec) -> dict[str, Any]:
    variant_token = f"_{variant}" if variant else ""
    target_name = f"{case.code}_{kind}_{case.case_id}{variant_token}_{index:02d}.png"
    source_path = SOURCE_ROOT / spec.source
    if not source_path.is_file():
        raise FileNotFoundError(f"Missing source panel asset: {source_path}")
    TARGET_ROOT.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source_path, TARGET_ROOT / target_name)
    panel_id = f"{case.code}_{kind}_{case.case_id}{variant_token}_{index:02d}"
    return {
        "id": panel_id,
        "position": index,
        "image_url": f"/assets/legacy/cases/fga16/{target_name}",
        "duration_ms": 5600,
        "transition": ("fade", "slide-left", "zoom", "cut")[index % 4],
        "effect": ("rain", "lamp-flicker", "still", "ink-wash")[index % 4],
        "caption": spec.caption,
        "bubbles": [
            _bubble(spec, panel_id, "DETECTIVE", spec.detective, appear=300, x=5, y=5, w=37, h=24, origin_x=72, origin_y=100),
            _bubble(spec, panel_id, "PARTNER", spec.partner, appear=2600, x=56, y=8, w=37, h=24, origin_x=15, origin_y=100),
        ],
    }


def _sequence(case: CaseSpec, kind: str, panels: tuple[PanelSpec, ...], variant: str | None = None) -> dict[str, Any]:
    return {
        "sequence_id": f"{case.case_id}_{kind}{f'_{variant}' if variant else ''}",
        "transition_in": "ink-wash" if kind == "OPENING" else "film-burn",
        "transition_out": "fade",
        "panels": [_panel(case, kind, variant, index, spec) for index, spec in enumerate(panels, 1)],
    }


def _script(case: CaseSpec) -> dict[str, Any]:
    return {
        "schema_version": "fga16-comic-v1",
        "case_id": case.case_id,
        "code": case.code,
        "title": case.title,
        "characters": {
            "DETECTIVE": {"name": "The Detective", "voice": "noir-detective"},
            "PARTNER": {"name": "The case file", "voice": "witness"},
        },
        "music": {"enabled": True, "url": MUSIC_URL, "volume": 0.18, "loop": True},
        "voice": {"enabled": True, "language": "en-US", "rate": 1.0, "pitch": 1.0},
        "defaults": {"duration_ms": 5600, "transition": "fade", "effect": "still", "typewriter": {"chars_per_second": 38, "cursor": True}},
        "sequences": {
            "opening": _sequence(case, "OPENING", case.opening),
            "closing": {"variants": {variant: _sequence(case, "CLOSING", panels, variant) for variant, panels in case.closing.items()}},
        },
    }


def build(*, write: bool) -> dict[str, Any]:
    written: list[str] = []
    panel_count = sum(len(case.opening) + sum(len(panels) for panels in case.closing.values()) for case in CASES)
    if write:
        TARGET_ROOT.mkdir(parents=True, exist_ok=True)
    for case in CASES:
        script = _script(case) if write else None
        path = CASE_ROOT / case.package_slug / "narrative" / "comic.yaml"
        if write:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(yaml.safe_dump(script, sort_keys=False, allow_unicode=True), encoding="utf-8")
        written.append(str(path.relative_to(ROOT)))
    return {"schema_version": "fga16-comic-v1", "cases": len(written), "panels": panel_count, "scripts": written, "written": write}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="write YAML scripts and copy every panel asset")
    args = parser.parse_args()
    print(json.dumps(build(write=args.write), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
