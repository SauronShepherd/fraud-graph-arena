"""Generate the complete, case-authored FGA-16 comic scripts and panel assets."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from PIL import Image, ImageOps


ROOT = Path(__file__).resolve().parents[1]
CASE_ROOT = ROOT / "case-packages"
SOURCE_ROOT = ROOT / "apps" / "web" / "public" / "assets" / "legacy" / "cases"
TARGET_ROOT = SOURCE_ROOT / "fga16"
MUSIC_URL = "/assets/legacy/audio/other-navigation-theme.mp3"

LEGACY_SHEETS: dict[str, dict[str, tuple[str, ...]]] = {
    "P1": {"OPENING": ("P1_OPEN_1.png", "P1_OPEN_2.png"), "CLOSING": ("P1_CLOSE_1.png", "P1_CLOSE_2.png")},
    "P2": {"OPENING": ("P2_OPEN_1.png",), "CLOSING": ("P2_CLOSE_1.png",)},
    "T1": {"OPENING": ("T1_OPEN_1.png",), "CLOSING": ("T1_CLOSE_1.png",)},
    "T2": {"OPENING": ("T2_OPEN_1.png",), "CLOSING": ("T2_CLOSE_1.png",)},
    "T3": {"OPENING": ("T3_OPEN_1.png",), "CLOSING": ("T3_CLOSE_1.png",)},
    "A1": {"OPENING": ("A1_OPEN_1.png",), "CLOSING": ("A1_CLOSE_1.png",)},
}

# The supplied legacy sheets are editorial pages made of two columns by three
# rows.  The bottom title strip is part of the page, not part of a vignette.
# T-series sheets end at the last vignette; the other supplied series have a
# small title strip below the grid.
LEGACY_VIGNETTE_COUNT = 6
LEGACY_TITLE_STRIP_CODES = {"P1", "P2", "A1"}


@dataclass(frozen=True, slots=True)
class LegacyVignetteScript:
    caption: str
    alt_text: str
    dialogue: tuple[tuple[str, str], ...]


def _legacy_script(caption: str, alt_text: str, *dialogue: tuple[str, str]) -> LegacyVignetteScript:
    return LegacyVignetteScript(caption, alt_text, tuple(dialogue))


# This is deliberately explicit data rather than a template. The wording is
# transcribed from the supplied artwork, with a short scene description for
# readers who use the transcript without the image. The artwork already has
# its own balloons, so these lines are transcript material, not a second visual
# layer.
LEGACY_VIGNETTE_SCRIPTS: dict[str, tuple[LegacyVignetteScript, ...]] = {
    "P1_OPEN_1.png": (
        _legacy_script("Hercule arrives at the Maddogg Investment Kennel as city investors begin to worry.", "Rainy Maddogg Investment Kennel entrance with the detective reading the warning sign.", ("DETECTIVE", "Wealthy dogs across the city are worried. Withdrawals are slowing down at Maddogg Investment Kennel.")),
        _legacy_script("Nina Newf separates administration from the ledgers while angry clients wait for answers.", "Nina Newf sits at the kennel desk while the detective listens to her administrative role.", ("NINA NEWF", "I'm only administration, Mr. D.O.G. I send out approved files and schedule meetings. I have no authority over payments or ledgers."), ("DETECTIVE", "Clients have been calling—angry. I just forward their concerns.")),
        _legacy_script("Hazel Hound explains why she trusted the Hound Circle and why the withdrawals now feel personal.", "Hazel Hound describes her investment and the friends who cannot withdraw their money.", ("HAZEL HOUND", "I trusted the club. The Hound Circle Association vetted the opportunity."), ("HAZEL HOUND", "I brought friends in because I believed in it. I never took referral commissions. I invested my own money too. Now my friends can't get their money out. I feel terrible.")),
        _legacy_script("Silas Setter keeps selling the exclusive opportunity while complaints accumulate.", "Silas Setter pitches an invitation-only investment opportunity to a group of dogs.", ("SILAS SETTER", "This isn't for everyone—it's by invite only. Spots are limited. Don't miss out on steady returns month after month.")),
        _legacy_script("The statement and complaint boards put smooth returns beside delayed withdrawals and missing answers.", "The detective studies a Maddogg statement, a complaint list and an investigation plan.", ("NARRATOR", "The statement rises every month while withdrawals are delayed, answers are unclear and promises keep slipping.")),
        _legacy_script("The first investigative question is whether new deposits are paying old investors.", "The detective sits beneath an investigation plan and identifies a possible new-money-for-old-money cycle.", ("DETECTIVE", "If the profits are fake—then someone is paying old investors with new money.")),
    ),
    "P1_OPEN_2.png": (
        _legacy_script("The detective identifies Maddogg Investment Kennel and Blue Bone Partners as the core structure.", "The detective points to the two firms and the two central actors on a case board.", ("DETECTIVE", "These two firms—and these two dogs—sit at the center of this case.")),
        _legacy_script("The board maps deposits into Blue Bone Partners and payout batches back to earlier investors.", "A pinned scheme diagram shows investors, account 7714, the bank and payout batches.", ("NARRATOR", "New money enters Blue Bone Partners account 7714. Payout batches go to earlier investors. New money in, old money out—that's the engine.")),
        _legacy_script("Vera Vellum keeps the books smooth by carrying false balances forward.", "Vera Vellum writes in a ledger while investor statements promise steady returns and consistent growth.", ("VERA VELLUM", "I keep the books looking beautiful. I roll false balances forward so the statements always show gains and growth.")),
        _legacy_script("A clean statement is compared with custody and settlement records that cannot find the trades.", "Two evidence boards contrast polished investor statements with missing custody and settlement activity.", ("NARRATOR", "The papers are real. The trades aren't.")),
        _legacy_script("Silas Setter continues recruiting even as investors report delayed withdrawals.", "Silas Setter presents an exclusive investment opportunity beside pending investor messages.", ("SILAS SETTER", "I keep recruiting aggressively—even as complaints pile up. I know the signs. I keep selling.")),
        _legacy_script("The opening closes with the goal of proving control, fabricated records and diverted money.", "The detective states the investigation goal beside a board of known actors and roles.", ("DETECTIVE", "Our goal is clear: prove who controlled the scheme, who fabricated the records, and who received the diverted money.")),
    ),
    "P1_CLOSE_1.png": (
        _legacy_script("The detective confronts Maxwell Maddogg Mutt with the records that disprove a legitimate investment programme.", "Maxwell Maddogg Mutt sits behind the Maddogg desk as the detective presents the case.", ("DETECTIVE", "Mr. Maxwell Maddogg Mutt, the records now show that this was never a legitimate investment program.")),
        _legacy_script("Later deposits entered account 7714 and earlier payouts followed from the same batch cycle.", "The detective points at a core fraud pattern showing later deposits funding earlier payouts.", ("DETECTIVE", "Later deposits flowed into the Blue Bone Partners account 7714, and earlier payouts went out soon after from the same batch cycle. That's Ponzi behavior. Earlier investors were paid with later investors' money.")),
        _legacy_script("The financial operator made false reconciliations and routed payments to make the scheme look stable.", "Vera Vellum sits beside a board listing false reconciliations, smooth statements and payment routing.", ("DETECTIVE", "Vera Vellum created false reconciliations, smooth statement positions, and payment routing that made the scheme look stable.")),
        _legacy_script("Silas Setter knew withdrawals were failing and continued recruiting.", "Silas Setter holds a phone while the board records that recruiting continued after withdrawal trouble.", ("DETECTIVE", "Silas Setter knew withdrawal trouble was working behind the scenes—and kept recruiting anyway.")),
        _legacy_script("The money trail leads from Blue Bone Partners to Maxwell's personal account.", "The detective points through a diverted-money diagram ending at Maxwell Maddogg Mutt's personal account.", ("DETECTIVE", "The money trail doesn't lie. Diverted funds from Blue Bone Partners ended up in your personal account, Mr. Mutt. You received the diverted money personally.")),
        _legacy_script("The detective assigns control, financial-operation and recruitment roles and closes the case.", "The detective identifies Maxwell, Vera and Silas beside the final fraud-pattern summary.", ("DETECTIVE", "Maxwell Maddogg Mutt—you were the principal, the controller. Vera Vellum—you were the knowing financial operator. Silas Setter—you were the knowing recruiter."), ("DETECTIVE", "The pattern of deposits, payouts, false statements, and diversion leaves no innocent explanation. This case is closed.")),
    ),
    "P1_CLOSE_2.png": (
        _legacy_script("Hazel is cleared as an unwitting investor rather than a culprit.", "Hazel Hound listens as the detective explains why referral activity did not make her culpable.", ("DETECTIVE", "Hazel, you were an unwitting victim, not a culprit. You referred friends because you believed in the investment and never took referral commissions. Centrality and the Hound-Circle code did not make you culpable.")),
        _legacy_script("Nina is cleared because she handled approved files without ledger or payment authority.", "Nina Newf sits behind the administration desk while the detective explains her limited permissions.", ("DETECTIVE", "Nina, you shared office infrastructure and sent approved files as directed. You had no ledger-edit or payment authority.")),
        _legacy_script("The case summary separates the controller, false-book operator and recruiter from the protected actors.", "A case summary board lists Maxwell, Vera and Silas with their separate fraud roles.", ("NARRATOR", "The culprits are separated by role: controller and diversion, false books and routing, recruitment and pressure.")),
        _legacy_script("The detective apologises to the investors whose losses were hidden by fabricated statements.", "The detective addresses a group of affected investors in the Maddogg office.", ("DETECTIVE", "To you—Bernard, Clara, Gideon, and too many others—I'm sorry. Fabricated statements and smooth returns hid the losses until the scheme became unsustainable.")),
        _legacy_script("The final diagram explains the affinity referrals, later deposits, false statements and diverted transfers.", "A four-step board shows how referrals, later deposits, false statements and diverted transfers worked together.", ("NARRATOR", "No real investments. No real profits. Just a temporary lie.")),
        _legacy_script("The detective closes the Maddogg file with a promise to follow the money and protect innocent people.", "The detective holds the closed Maddogg case beside a checklist confirming protection and diversion.", ("DETECTIVE", "The money never lies. Follow it, and the truth always surfaces. Innocent people deserve protection—and that's a promise I never break.")),
    ),
    "P2_OPEN_1.png": (
        _legacy_script("Copper Paw Tools reports a missing payment for real goods and a real invoice.", "Rain falls outside Copper Paw Tools as the detective reads the missing-payment complaint.", ("DETECTIVE", "Copper Paw Tools says a payment went missing. Real goods, real invoice—but the money never arrived.")),
        _legacy_script("Victor Hound confirms that the order and invoice were sent but the payment failed afterward.", "Victor Hound explains the unpaid Copper Paw Tools order at the customer-relations desk.", ("VICTOR HOUND", "We shipped the order. We sent the invoice. But we haven't been paid. Something went wrong after that.")),
        _legacy_script("Bea Barkley denies authorising an exceptional payment while travelling.", "Bea Barkley says she did not authorise the urgent payment at an airport desk.", ("BEA BARKLEY", "I'm Bea Barkley. I'm the CEO and I'm travelling all week. I did not authorize any exceptional payment. I didn't even know there was an urgent request.")),
        _legacy_script("Penny Pug followed an urgent email that appeared to come from Bea.", "Penny Pug describes the urgent payment email beside the accounts-payable records.", ("PENNY PUG", "I got an urgent email that looked like it was from Bea. It said pay today to meet a deadline. I followed our process.")),
        _legacy_script("The real and forged invoices share an amount and invoice number but use different beneficiary accounts.", "A board compares the legitimate Copper Paw invoice ending 2207 with the forged invoice ending 8842.", ("NARRATOR", "Same numbers, different account. The lookalike domain and altered beneficiary account are the break in the trail.")),
        _legacy_script("The opening points to CEO impersonation, a compromised mailbox and invoice substitution.", "The detective studies the investigation plan for the CEO-barked-twice case.", ("DETECTIVE", "Looks like CEO impersonation, a compromised mailbox, an invoice substitution. Time to follow the facts—and the money.")),
    ),
    "P2_CLOSE_1.png": (
        _legacy_script("The investigation distinguishes a stolen conversation from a bad invoice.", "The detective studies the CEO impersonation scheme at the investigation office.", ("DETECTIVE", "The pieces fit now. It wasn't a bad invoice. It was a stolen conversation.")),
        _legacy_script("Rowan coordinated the impersonation, Ivy entered Penny's mailbox and Grant controlled the mule account.", "The detective points to the three culprits and the Nightjar Solutions account 8842.", ("DETECTIVE", "Rowan coordinated the impersonation. Ivy broke into Penny's mailbox. Grant controlled the mule account.")),
        _legacy_script("Bea, Penny, Conrad and Victor are cleared as victims or properly exposed employees.", "Four protected actors give statements beneath a board marked wrongly exposed and properly cleared.", ("BEA BARKLEY", "I never approved the exceptional payment."), ("PENNY PUG", "My mailbox was compromised."), ("CONRAD CORGI", "I approved what looked like a valid exception."), ("VICTOR HOUND", "We sent the real invoice, not the forged one.")),
        _legacy_script("The real and forged invoices prove that the account number changed while the identifying numbers stayed the same.", "Two clipped invoices show the same invoice and purchase numbers with accounts 2207 and 8842.", ("NARRATOR", "Lookalike domains hide the altered beneficiary account. The invoice numbers alone do not tell the whole story.")),
        _legacy_script("The money flow traces the first payment into Nightjar Solutions and then through the mule accounts.", "A money-flow board shows the 420,000 BSC payment and the recovered, returned and stopped amounts.", ("NARRATOR", "The first payment reached Nightjar Solutions. Later payments were held, returned or stopped before disbursement.")),
        _legacy_script("The close names the impersonation mechanism and clears the people who were used by it.", "The detective closes the CEO Barked Twice file beside the payment-flow evidence.", ("DETECTIVE", "CEO impersonation compromised the mailbox, forged the invoice and substituted the account. Nightjar received the money, then dispersed it. Bea, Penny, Conrad and Copper Paw were victims—not culprits. Case closed.")),
    ),
    "T1_OPEN_1.png": (
        _legacy_script("Biscuit Corner is closing when a register discrepancy is reported.", "Rainy Biscuit Corner storefront at closing time.", ("NARRATOR", "Biscuit Corner. Closing time.")),
        _legacy_script("Nell Newf asks the detective to investigate Register 2.", "Nell Newf speaks with the detective beside the register at Biscuit Corner.", ("NELL NEWF", "Detective, thanks for coming so quickly. You said a register came up short?")),
        _legacy_script("The register is short by 120 BSC, with 700 counted against an expected 820.", "Nell and the detective compare the Register 2 total and the counted amount.", ("NELL NEWF", "Register 2 is short by 120 BSC."), ("DETECTIVE", "How much should have been there?"), ("NELL NEWF", "820. We counted 700.")),
        _legacy_script("The evening-shift access record names Buster but does not yet prove that he took the money.", "The detective and Nell discuss Buster Bulldog's access to Register 2.", ("DETECTIVE", "Who worked the drawer?"), ("NELL NEWF", "Buster Bulldog handled the evening shift. Do you know if he took it?"), ("DETECTIVE", "No. I only know the numbers don't match.")),
        _legacy_script("Nell loads the opening records so the board can compare staff, register activity and the missing amount.", "Opening records for the employee roster, register audit, closing reconciliation and incident report lie on the desk.", ("NELL NEWF", "I loaded the opening records into the case. These tell us who worked, what the register did, and what was missing."), ("DETECTIVE", "Good. We start with what the board already shows.")),
        _legacy_script("The detective refuses to make Buster a suspect before inspecting the graph.", "The detective asks whether Buster is already a suspect while the opening records remain visible.", ("DETECTIVE", "Is Buster already our suspect?"), ("NELL NEWF", "Not yet."), ("DETECTIVE", "Working Register 2 explains access. It does not prove guilt. Now we follow the graph.")),
    ),
    "T1_CLOSE_1.png": (
        _legacy_script("The case opens with four records linking Buster, Nell, Biscuit Corner and Register 2.", "The detective and Nell stand beside the investigation board and the four opening records.", ("DETECTIVE", "All right. The case opens with four records."), ("DETECTIVE", "Buster Bulldog. Nell Newf. Biscuit Corner. Register 2. That tells you who was around the drawer.")),
        _legacy_script("Nell agrees that the records show context, while the detective insists on records tied to the missing amount.", "The detective and Nell distinguish context from proof beside the case board.", ("NELL NEWF", "Yes, it shows context."), ("NELL NEWF", "But context is not proof."), ("DETECTIVE", "So we need records tied to the missing 120 BSC."), ("NELL NEWF", "Exactly.")),
        _legacy_script("The detective asks Genie for records connected to the 120 BSC shortage.", "The detective types a precise Genie question at the case desk.", ("DETECTIVE", "Genie, show the records connected to the 120 BSC shortage."), ("NARRATOR", "A precise question.")),
        _legacy_script("The records form a chain from login to drawer opening, shortage and admission.", "The detective and Nell inspect the four-record chain that turns access into a testable lead.", ("DETECTIVE", "Now we have a chain. Not just a suspect.")),
        _legacy_script("Buster logs in, the drawer opens with no sale, the till closes short and a next-day message admits the theft.", "A timeline board connects Buster's login, the manual drawer opening, the shortage and his admission message.", ("DETECTIVE", "First, Buster logs into Register 2. Later, the drawer is opened with no sale. At closing, the till is 120 BSC short. The next morning, Buster sends a message admitting he took the 120.")),
        _legacy_script("The graph exposes access, action, loss and admission, clearing Nell and supporting the Buster conclusion.", "The detective holds Buster's admission while Nell stands beside the connected records.", ("DETECTIVE", "The graph gives you access, action, loss and admission."), ("NELL NEWF", "Exactly."), ("DETECTIVE", "That makes Buster our culprit—and clears you. Case T1 begins.")),
    ),
    "T2_OPEN_1.png": (
        _legacy_script("The Academy Records Wing introduces a lesson about connections.", "The detective arrives at the Fraud Graph Academy Records Wing in the rain.", ("DETECTIVE", "Academy Records Wing. Another lesson in the books.")),
        _legacy_script("The analyst frames the lesson as a question about connections.", "The detective and an Academy analyst begin the lesson in the records room.", ("ANALYST", "Detective, tonight's lesson is about connections."), ("DETECTIVE", "What kind of connections?")),
        _legacy_script("Alpha, Beta and Gamma pay one another in a circular pattern.", "Three company cards show Alpha paying Beta, Beta paying Gamma and Gamma paying Alpha.", ("ANALYST", "Three companies moved money in a circle this morning. Alpha paid Beta. Beta paid Gamma. Gamma paid Alpha."), ("DETECTIVE", "A loop is a pattern, not yet a verdict.")),
        _legacy_script("Similar Corgi identities create one possible match and one dangerous false merge.", "Three identity cards compare Cypher Corgi, C. Corgi and Cypher Corgi.", ("ANALYST", "There's more. Cypher Corgi and C. Corgi may be the same identity. Cypher Corgi may only be a similar name."), ("DETECTIVE", "So one merge may be right, and another may be dangerously wrong.")),
        _legacy_script("Blue Bowl Bakery shares infrastructure with the case without necessarily belonging to the fraud.", "Blue Bowl Bakery, a shared address and a circular collar appear as separate evidence cards.", ("ANALYST", "Blue Bowl Bakery shares infrastructure with part of the case, but it may be entirely legitimate."), ("NARRATOR", "Shared infrastructure does not equal fraud.")),
        _legacy_script("The Academy lesson ends with identity, money and innocence as separate questions.", "The detective lists the investigation plan beside the bakery and identity cards.", ("DETECTIVE", "Confirm the real identity link. Reject the false one. Follow the money. Separate the innocent bakery from the fraud cycle. We test every connection before we trust it.")),
    ),
    "T2_CLOSE_1.png": (
        _legacy_script("The detective explains why Cypher Corgi was merged with C. Corgi but not with the unrelated similar name.", "The detective compares three Corgi identity records with the Academy dog.", ("DETECTIVE", "I merged Cypher Corgi with C. Corgi. The records point to one dog, not two."), ("DETECTIVE", "And Cypher Corgi? A similar name, but a different identity. She stays out of this.")),
        _legacy_script("The directed payment cycle shows Alpha, Beta and Gamma paying around a circle.", "A chalkboard displays the directed Alpha-Beta-Gamma payment cycle.", ("DETECTIVE", "Alpha paid Beta. Beta paid Gamma. Gamma paid Alpha. The money ran in a circle.")),
        _legacy_script("Shared administrative device and IP evidence strengthens the identity link.", "Device and IP log boards show the same administrative device and shared logins.", ("DETECTIVE", "Your logins also shared the same administrative device and IP.")),
        _legacy_script("Blue Bowl Bakery is investigated as shared infrastructure rather than as the fraud mechanism.", "The detective asks about Blue Bowl Bakery beside the bakery storefront.", ("DETECTIVE", "What about the bakery?"), ("DETECTIVE", "Blue Bowl Bakery shared infrastructure, not the fraud. That is a connection, not a conviction.")),
        _legacy_script("The bakery is cleared because it has no control, direct payments or benefit from the cycle.", "A bakery board marks infrastructure as present but the fraud mechanism as absent.", ("NARRATOR", "Shared address, kiosk and network are infrastructure. No control, no direct payments and no benefit: cleared.")),
        _legacy_script("The close confirms the correct merge, prevents the false merge and establishes the directed cycle.", "The detective closes the circular-collar case beside the final checklist.", ("DETECTIVE", "Correct merge. False merge prevented. Directed cycle established. Cypher Corgi, you are the primary controller. The pattern is clear. The case is closed.")),
    ),
    "T3_OPEN_1.png": (
        _legacy_script("The City Kennels Department receives a suspicious invoice from Moonlit Advisory.", "The detective stands outside the City Kennels Department Accounts Payable Office in the rain.", ("DETECTIVE", "Case T3 D.O.G. An invoice that may have been paid before it truly existed.")),
        _legacy_script("Tara Terrier reports that Moonlit Advisory was paid 4,800 BSC while suspicion falls on her department.", "Tara Terrier explains the Moonlit Advisory payment beside the invoice files.", ("TARA TERRIER", "We paid Moonlit Advisory 4,800 BSC for invoice GI-404. Now suspicion is falling on my department.")),
        _legacy_script("GI-401 is a normalized control example, while GI-404 has the impossible order payment, file and approval.", "Two timeline boards compare the legitimate GI-401 control with the suspicious GI-404 sequence.", ("DETECTIVE", "Not every odd date is fraud. Take invoice GI-401—it only looks strange because of time zones."), ("DETECTIVE", "But GI-404 is different. The payment happened before the file and approval existed.")),
        _legacy_script("The GI-404 chronology shows payment before file creation, vendor login and approval.", "A chronology board marks the GI-404 payment before the file, login and approval.", ("DETECTIVE", "For GI-404, the payment precedes the file, login, and approval. This is an impossible business sequence.")),
        _legacy_script("Statements and access records conflict, so the case protects Tara while it checks the independent evidence.", "Milo Mutt and Tara Terrier statements sit beside Tara's access records and a comparative-evidence folder.", ("MILO MUTT", "Tara requested backdating from them to get paid faster."), ("TARA TERRIER", "I did not request any backdating. I follow the process."), ("DETECTIVE", "We don't accuse. We verify. Let the records speak.")),
        _legacy_script("The investigation plan asks Genie to normalize time, identify control and protect Tara unless evidence implicates her.", "The detective lists precise Genie questions, UTC normalization, control, missing documents and protection for Tara.", ("DETECTIVE", "Ask precise questions. Normalize the times. Check the sources. Don't jump to blame. Justice for the kennels depends on the truth.")),
    ),
    "T3_CLOSE_1.png": (
        _legacy_script("The records establish who controlled Moonlit Advisory and where the 4,800 BSC went.", "The detective interviews Vera Vizsla beneath the Moonlit Advisory sign.", ("DETECTIVE", "The records have established who controlled Moonlit Advisory and where the 4,800 BSC payment went.")),
        _legacy_script("The ownership and payment boards connect Vera Vizsla to Moonlit Advisory and the received payment.", "A control-and-payment board identifies Vera Vizsla and account 4040 as the payment destination.", ("DETECTIVE", "You, Vera Vizsla, controlled the company that received the money.")),
        _legacy_script("The GI-404 chronology shows payment before file creation, vendor login and approval.", "The detective points at the GI-404 chronology with the impossible payment-first sequence.", ("DETECTIVE", "For GI-404, the payment precedes the file, login, and approval. This is an impossible business sequence.")),
        _legacy_script("GI-401 remains a legitimate normalized control; GI-404 does not.", "A comparative board marks GI-401 legitimate and GI-404 an impossible sequence.", ("DETECTIVE", "Not every odd date is fraud. GI-401 was legitimate after normalization. GI-404 is not.")),
        _legacy_script("Milo's statement is weighed against independent records that protect Tara.", "The detective compares Milo Mutt's statement with Tara Terrier's protected access records.", ("DETECTIVE", "Milo Mutt's statement was heard, but the independent records outweigh it.")),
        _legacy_script("The case closes with Vera identified and Tara protected with high confidence.", "The detective presents the T3 summary checklist beside the protected Tara record.", ("DETECTIVE", "The facts lead to one conclusion. Vera Vizsla is the primary culprit. Tara Terrier is protected. This case is closed—with high confidence.")),
    ),
    "A1_OPEN_1.png": (
        _legacy_script("Bone Ledger Capital looks polished from the sidewalk, but the complaint says the books are polished too.", "Rainy Bone Ledger Capital entrance with the detective studying the polished financial office.", ("DETECTIVE", "Bone Ledger Capital looked polished from the sidewalk. The complaint said the books were polished too.")),
        _legacy_script("Nora Newf describes steady statements while lenders keep asking about obligations that never stay on the page.", "Nora Newf reviews quarterly statements while hidden liabilities become the question.", ("NORA NEWF", "The statements show steady strength, but lenders keep asking about obligations that never seem to stay on the page."), ("DETECTIVE", "Hidden liabilities? That's what it feels like.")),
        _legacy_script("Custody records do not fully match the assets listed in the reports.", "Curtis Collie compares the assets schedule with the custody register.", ("CURTIS COLLIE", "Some assets listed in their reports do not fully match what custody records actually hold."), ("DETECTIVE", "So the statements may be claiming more than custody can verify.")),
        _legacy_script("April Airedale distinguishes a legitimate River Kennel SPV from the Hollow Bone structure.", "April Airedale compares legitimate River Kennel Leasing with the debt-heavy Hollow Bone Funding SPV.", ("APRIL AIREDALE", "Not every SPV is a trick. River Kennel Leasing has a real asset and a real purpose."), ("APRIL AIREDALE", "But Hollow Bone Funding keeps absorbing debt, guarantees, and journals that don't make clean economic sense.")),
        _legacy_script("The boardroom suggests false journals and shell-like entities are hiding the published picture.", "Bruno Bloodhound and Clara Cocker review journals and ledger entries in the accounting office.", ("NARRATOR", "Someone may be using false journals and shell-like entities to keep the published picture clean.")),
        _legacy_script("The case is about hidden debt, polished numbers and accounting used as camouflage.", "The detective opens the Bone Ledger investigation plan beneath a lamp.", ("DETECTIVE", "This one isn't about a missing cash drawer. It's about hidden debt, polished numbers, and who turned accounting into camouflage.")),
    ),
    "A1_CLOSE_1.png": (
        _legacy_script("The public numbers were polished while liabilities were pushed out of sight.", "The detective studies the polished-statements-to-hidden-liabilities flowchart.", ("DETECTIVE", "The pattern is clear now. The public numbers were polished, but the liabilities were pushed out of sight.")),
        _legacy_script("The structure board identifies Bruno as controller and Clara as the bookkeeper who maintained the camouflage.", "A board lists Bruno Bloodhound as principal controller and Clara Cocker as chief bookkeeper.", ("DETECTIVE", "Bruno controlled the structure. Clara kept the ledger camouflage working.")),
        _legacy_script("Protected actors are separated from sham structures and false journals.", "Nora, Curtis and April appear under a protected-actors heading beside the SPV comparison.", ("NARRATOR", "The reported, verified and reviewed actors did not control the scheme.")),
        _legacy_script("The investigation distinguishes a legitimate SPV with purpose from a sham SPV hiding obligations.", "The detective compares River Kennel Leasing's legitimate purpose with Hollow Bone Funding's sham indicators.", ("DETECTIVE", "An SPV isn't guilty by existing. The question is whether it holds a real purpose—or hides a liability.")),
        _legacy_script("The money and liability flow shows hidden loans, false journals and intercompany obligations moved out of view.", "A flowchart traces lenders through Bone Ledger Capital into Hollow Bone Funding and hidden obligations.", ("NARRATOR", "The ledger was used to move risk out of view, not out of existence.")),
        _legacy_script("The case closes with Bruno and Clara responsible while Nora, Curtis and April are protected.", "The detective closes the Bone Ledger file beside the final case summary.", ("DETECTIVE", "Bruno Bloodhound and Clara Cocker used sham structures, false journals, and hidden guarantees to mislead lenders and investors. Nora Newf, Curtis Collie, and April Airedale are protected. Case closed.")),
    ),
}



@dataclass(frozen=True, slots=True)
class PanelSpec:
    source: str
    caption: str
    detective: str
    partner: str
    style: str = "speech"
    sheet_page: int | None = None
    vignette: int | None = None
    embedded_dialogue: bool = False
    alt_text: str | None = None
    dialogue: tuple[tuple[str, str], ...] | None = None
    branch_note: str | None = None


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


def _legacy_panel_specs(case: CaseSpec, kind: str, panels: tuple[PanelSpec, ...], variant: str | None = None) -> tuple[PanelSpec, ...]:
    """Expand each supplied 2x3 sheet into six explicitly authored vignettes."""

    expanded: list[PanelSpec] = []
    for sheet_page, source in enumerate(LEGACY_SHEETS.get(case.code, {}).get(kind, ()), start=1):
        base = panels[min(sheet_page - 1, len(panels) - 1)]
        scripts = LEGACY_VIGNETTE_SCRIPTS.get(source)
        if scripts is None or len(scripts) != LEGACY_VIGNETTE_COUNT:
            raise KeyError(f"Missing explicit legacy vignette script for {source}")
        for vignette, authored in enumerate(scripts, start=1):
            expanded.append(
                PanelSpec(
                    source=source,
                    caption=authored.caption,
                    detective=authored.dialogue[0][1] if authored.dialogue else base.detective,
                    partner=authored.dialogue[1][1] if len(authored.dialogue) > 1 else base.partner,
                    style=base.style,
                    sheet_page=sheet_page,
                    vignette=vignette,
                    embedded_dialogue=True,
                    alt_text=authored.alt_text,
                    dialogue=authored.dialogue,
                    branch_note=(f"{variant.title()} outcome: {base.caption}" if variant else None),
                )
            )
    return tuple(expanded)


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
    # Bubble ids are contract identifiers, not display labels.  Some of the
    # authored legacy dialogue uses a character name (for example ``NELL
    # NEWF``), so normalize whitespace/punctuation before writing the id.
    speaker_token = re.sub(r"[^a-z0-9_-]+", "-", speaker.lower()).strip("-")
    return {
        "id": f"{panel_id.lower()}-{speaker_token}",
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


def _crop_legacy_sheet(source_path: Path, target_path: Path, *, case_code: str, sheet_page: int, vignette: int) -> None:
    """Write one deterministic vignette crop from a supplied comic sheet."""

    if vignette < 1 or vignette > LEGACY_VIGNETTE_COUNT:
        raise ValueError(f"Invalid legacy vignette index: {vignette}")
    with Image.open(source_path) as source:
        image = ImageOps.exif_transpose(source).convert("RGB")
        width, height = image.size
        if height <= width * 1.1:
            raise ValueError(
                f"Legacy source {source_path.name} is not a 2x3 portrait sheet; "
                "pass --legacy-source-root pointing to the supplied composite sheets"
            )
        margin = max(2, round(min(width, height) * 0.004))
        left, top, right = margin, margin, width - margin
        bottom = round(height * (0.945 if case_code in LEGACY_TITLE_STRIP_CODES else 0.998))
        bottom = max(top + 3, bottom - margin)
        grid_width = right - left
        grid_height = bottom - top
        column = (vignette - 1) % 2
        row = (vignette - 1) // 2
        cell_width = grid_width / 2
        cell_height = grid_height / 3
        # Leave a deliberate safety gutter around every cell. The source
        # sheets have dark editorial rules that are visually close to the
        # artwork; a tiny crop margin leaks the next row/column into the
        # playable vignette at the browser's image edge.
        gap = max(14, round(min(width, height) * 0.02))
        x0 = round(left + column * cell_width) + gap
        x1 = round(left + (column + 1) * cell_width) - gap
        y0 = round(top + row * cell_height) + gap
        y1 = round(top + (row + 1) * cell_height) - gap
        if x1 <= x0 or y1 <= y0:
            raise ValueError(f"Could not crop vignette {vignette} from {source_path.name}")
        target_path.parent.mkdir(parents=True, exist_ok=True)
        image.crop((x0, y0, x1, y1)).save(target_path, format="PNG", optimize=True)


def _source_path(source_name: str, *, legacy_source_root: Path) -> Path:
    is_legacy_sheet = any(source_name in sheets[kind] for sheets in LEGACY_SHEETS.values() for kind in sheets)
    if is_legacy_sheet:
        candidate = legacy_source_root / source_name
        if candidate.is_file():
            return candidate
        raise FileNotFoundError(
            f"Missing legacy composite source: {candidate}. "
            "Pass --legacy-source-root <folder containing P1_OPEN_1.png, ...> "
            "or set FGA_LEGACY_SOURCE_ROOT before running the generator."
        )
    return SOURCE_ROOT / source_name


def _art_metadata(spec: PanelSpec, *, kind: str, variant: str | None) -> tuple[str, str, bool]:
    """Return auditable provenance, branch art and fallback status for a panel."""

    if spec.sheet_page is not None:
        return "legacy-sheet", "LEGACY_SHEET", False
    source_token = spec.source.upper()
    if source_token.startswith("ENV-"):
        return "shared-environment", "ENVIRONMENT", True
    match = re.search(r"-(OPEN|CLEAN|PARTIAL|COLD|BUDGET)-", source_token)
    art_variant = match.group(1) if match else "AUTHORED"
    expected_variant = {"EXCELLENT": "CLEAN", "PARTIAL": "PARTIAL", "FAILED": "COLD"}.get(variant)
    fallback = kind == "CLOSING" and expected_variant is not None and art_variant != expected_variant
    return "case-specific", art_variant, fallback


def _panel(case: CaseSpec, kind: str, variant: str | None, index: int, spec: PanelSpec, *, legacy_source_root: Path) -> dict[str, Any]:
    variant_token = f"_{variant}" if variant else ""
    # A legacy source sheet is fixed artwork shared by the three possible
    # closing outcomes. The branch-specific dialogue remains in YAML, while
    # the crop itself is stored once instead of tripling the binary payload.
    asset_variant_token = "" if spec.sheet_page is not None else variant_token
    if spec.sheet_page is not None and spec.vignette is not None:
        target_name = f"{case.code}_{kind}_{case.case_id}{asset_variant_token}_{spec.sheet_page:02d}_{spec.vignette:02d}.png"
    else:
        target_name = f"{case.code}_{kind}_{case.case_id}{asset_variant_token}_{index:02d}.png"
    source_path = _source_path(spec.source, legacy_source_root=legacy_source_root)
    if not source_path.is_file():
        raise FileNotFoundError(f"Missing source panel asset: {source_path}")
    TARGET_ROOT.mkdir(parents=True, exist_ok=True)
    target_path = TARGET_ROOT / target_name
    if spec.sheet_page is not None and spec.vignette is not None:
        _crop_legacy_sheet(source_path, target_path, case_code=case.code, sheet_page=spec.sheet_page, vignette=spec.vignette)
    else:
        shutil.copy2(source_path, target_path)
    panel_id = f"{case.code}_{kind}_{case.case_id}{variant_token}_{index:02d}"
    dialogue = spec.dialogue or (("DETECTIVE", spec.detective), ("PARTNER", spec.partner))
    transcript_parts = [spec.caption, *(f"{speaker}: {text}" for speaker, text in dialogue)]
    if spec.branch_note:
        transcript_parts.append(spec.branch_note)
    transcript = " ".join(transcript_parts)
    art_source, art_variant, art_fallback = _art_metadata(spec, kind=kind, variant=variant)
    return {
        "id": panel_id,
        "position": index,
        "image_url": f"/assets/legacy/cases/fga16/{target_name}",
        "duration_ms": 5600,
        "transition": ("fade", "slide-left", "zoom", "cut")[index % 4],
        "effect": ("rain", "lamp-flicker", "still", "ink-wash")[index % 4],
        "caption": spec.caption,
        "alt_text": spec.alt_text or f"{case.title}, {kind.lower()} vignette {index}: {spec.caption}",
        "transcript": transcript,
        "embedded_dialogue": spec.embedded_dialogue,
        "art_source": art_source,
        "art_variant": art_variant,
        "art_fallback": art_fallback,
        "bubbles": [
            _bubble(
                spec,
                panel_id,
                speaker,
                text,
                appear=300 + dialogue_index * 1800,
                x=5 if dialogue_index % 2 == 0 else 56,
                y=5 if dialogue_index % 2 == 0 else 8,
                w=37,
                h=24,
                origin_x=72 if dialogue_index % 2 == 0 else 15,
                origin_y=100,
            )
            for dialogue_index, (speaker, text) in enumerate(dialogue)
        ],
    }


def _sequence(case: CaseSpec, kind: str, panels: tuple[PanelSpec, ...], variant: str | None = None, *, legacy_source_root: Path) -> dict[str, Any]:
    if LEGACY_SHEETS.get(case.code, {}).get(kind):
        panels = _legacy_panel_specs(case, kind, panels, variant)
    return {
        "sequence_id": f"{case.case_id}_{kind}{f'_{variant}' if variant else ''}",
        "transition_in": "ink-wash" if kind == "OPENING" else "film-burn",
        "transition_out": "fade",
        "panels": [_panel(case, kind, variant, index, spec, legacy_source_root=legacy_source_root) for index, spec in enumerate(panels, 1)],
    }


def _script(case: CaseSpec, *, legacy_source_root: Path) -> dict[str, Any]:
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
            "opening": _sequence(case, "OPENING", case.opening, legacy_source_root=legacy_source_root),
            "closing": {"variants": {variant: _sequence(case, "CLOSING", panels, variant, legacy_source_root=legacy_source_root) for variant, panels in case.closing.items()}},
        },
    }


def _sequence_panel_count(case: CaseSpec, kind: str, panels: tuple[PanelSpec, ...]) -> int:
    if LEGACY_SHEETS.get(case.code, {}).get(kind):
        return len(LEGACY_SHEETS[case.code][kind]) * LEGACY_VIGNETTE_COUNT
    return len(panels)


def build(*, write: bool, legacy_source_root: Path | None = None) -> dict[str, Any]:
    legacy_source_root = legacy_source_root or SOURCE_ROOT
    written: list[str] = []
    panel_count = sum(
        _sequence_panel_count(case, "OPENING", case.opening)
        + sum(_sequence_panel_count(case, "CLOSING", panels) for panels in case.closing.values())
        for case in CASES
    )
    if write:
        TARGET_ROOT.mkdir(parents=True, exist_ok=True)
    for case in CASES:
        script = _script(case, legacy_source_root=legacy_source_root) if write else None
        path = CASE_ROOT / case.package_slug / "narrative" / "comic.yaml"
        if write:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(yaml.safe_dump(script, sort_keys=False, allow_unicode=True), encoding="utf-8")
        written.append(str(path.relative_to(ROOT)))
    return {"schema_version": "fga16-comic-v1", "cases": len(written), "panels": panel_count, "scripts": written, "written": write}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="write YAML scripts and copy every panel asset")
    parser.add_argument(
        "--legacy-source-root",
        type=Path,
        default=Path(os.environ.get("FGA_LEGACY_SOURCE_ROOT", str(SOURCE_ROOT))),
        help="directory containing the supplied composite legacy sheets (P1_OPEN_1.png, etc.)",
    )
    args = parser.parse_args()
    print(json.dumps(build(write=args.write, legacy_source_root=args.legacy_source_root), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
