---
name: anime-ideation
description: Kingsley's rules for generating and checking anime/donghua concepts (steering rules R1-R4 plus the Power System Design principles). Use for any request to invent, expand, check or compare a series concept, a power system or a cold open. Trigger: /anime-ideation, or any "make me an anime/donghua idea" request.
---

# anime-ideation

Use this whenever the task is to invent, expand, check or compare a series concept (anime, donghua, manhwa), a power system, or a cold open. The repo at `~/Desktop/Ideation` runs the machinery (`make quick SEED=...`, `make diagnose TEXT=...`, the notes index in `notes/`); this skill holds the taste rules the machinery is steered by. Concepts and cards are private: they live only in `seeds/` and `build/quick/` (mirrored to the data repo, never the public one).

## Steering rules (mirror of `steering/rules.yaml`; the file wins if they differ)
- **R1 (soft):** the MC is legibly the strongest without holding the biggest number, through creative use of the power as a medium, or through a cost nobody else pays, or both.
- **R2 (soft):** power affinities come from domains of meaning, not elements; each affinity is a named entity bound to a host, with its own history; the power is derived from the concept, not assigned to it.
- **R3 (soft):** the premise is built out from the fight: a cold-open image first, then the medium, the cost, the engine, the world.
- **R4 (soft):** power is gated through hard work and effort: the hero may become the strongest, but mastery is earned step by step, the way the Avatar must master every element.
- **R5 (soft):** if power is bought with a vow, a self-imposed restriction or a contract, the concept must say how it differs from Chainsaw Man's devil contracts and Hunter x Hunter's Nen conditions on what the bound thing embodies and on what it costs; otherwise the vow stays a sub-mechanic inside a larger system, never the system itself.
- Kingsley's taste, stated 2026-09-27: battle shonen in the style of Naruto, Solo Leveling, One Piece, Bleach and Parasyte; one-sentence hooks as strong as Dragon Raja's and Invincible's; masks activated like Ichigo's hollow mask; wild uncontrollable forms like young Naruto's Kyuubi mode. Not: "spirit of an idea" powers for a battle shonen unless the fights stay physical and visceral.
- Kingsley's caution, stated 2026-09-27: be careful with self-imposed restrictions and vows as a power system. Chainsaw Man revitalized pay-for-power (devil contracts, blood, body parts, lifespan; devils embody human fears) and brought new breadth, so a vow or deal system must clear Chainsaw Man and Hunter x Hunter's Nen conditions on the axis (what the thing embodies) and on the cost, or stay a sub-mechanic inside a larger system. Census check the same day: the vow cell rests on two old anchors (HxH 2011, Mob Psycho 2016); the only recent pure vow show (Undead Unluck 2023) sits at 132k, while Chainsaw Man tops a 27-title contract cell.

## Power System Design

General rules for any new power system. Apply all five; each one is a check the concept must pass.

### 1. The semantic affinity axis
Build the axis of powers from **domains of meaning**, not elemental categories. Fire, ice and earth are weak axes: they produce moves, not characters. Each affinity is a **named entity bound to a host**, with its own history and its own character line (what it wants, what it did to earlier hosts), and the ability **falls out of the concept** rather than being assigned to it. Reference: Naruto's tailed beasts. The one-through-nine count is an arbitrary closed scaffold; the value is the semantic layer built on top (each beast is a person with a grudge, a history and a relationship to its host).
*Check:* for every affinity, can you write its name, its concept, the power the concept implies, and what it did to two earlier hosts? If the power came first and the concept was fitted to it, redo it.

### 2. The set-structure spectrum
Pick the shape of the set **deliberately**, and know its tradeoffs:
| Shape | Example | Gains | Costs |
|---|---|---|---|
| **Arbitrary closed set** | Naruto's nine tailed beasts | every member is load-bearing; the set can be counted, collected, hunted; each host matters | the world feels small once the set is known; adding a tenth breaks it |
| **Middle path: fixed base categories, unbounded sub-disciplines** | Avatar's four elements → lightning, metal, blood | a graspable frame with room to invent; mastery has a shape (learn the bases, then the branches) | sub-disciplines drift toward "elements" unless each is gated by character and effort |
| **Open, endless variety** | Devil Fruits, Stands, Quirks | the world feels huge; every new character brings a new power | each power is lighter; the set can't be completed; the hero's power must be justified against infinite alternatives |
| **Pantheon** | gods, saints, named spirits with lore | powers are people with stories; the set carries history | the lore competes with the fights unless every god's power is legible in one line |
*Check:* the concept names which shape it uses and why, and what the shape costs.

### 3. Medium, not tool
A **tool has a function**; a **medium has properties**. Rubber-as-tool is "stretch to punch far." Rubber-as-medium is "stores energy, is airtight, doesn't conduct," and **every property is a door** (Gear Second and Gear Third are properties of rubber, not new powers). Define each power kit as a medium with **enumerated properties** (at least five for a lead), never as a move list. Escalations reinterpret a property the audience already knows; they never add a property from nowhere.
*Check:* list the properties; for each planned escalation, name the property it reinterprets.

### 4. The MC power-superiority trope
The MC must be **legibly the strongest without holding the biggest number**. Two mechanisms; use at least one, ideally both:
- **(a) The open question.** The MC treats the ability as an open question and uses it for things it was never for. Naruto partners with the Nine-Tails instead of caging it, and more tails never meant more power; Luffy reinterprets a joke fruit into Gears while cooler fruits exist all around him.
- **(b) The cost nobody pays.** The MC pays a price no one else will. Gon sacrifices everything for Nen while being plainly weaker than Killua; Goku trains hardest and has the highest affinity for fighting itself, not the biggest inheritance.
*Check:* write the sentence "he wins because he ___, which no one else does," and make sure the blank isn't "has more."

### 5. The fight-first hook
Open **cold on a fight**: a feral, ugly transformation with **zero explanation**, so the audience's first want is "what world makes this possible?" Build the premise out from the fight, not lore-first: the transformation, then the medium it implies, then the cost, then the engine, then the world. A cold open that needs a caption has failed.
*Check:* the cold open beat sheet contains no exposition line, and the win is ugly.

## Output contract for a concept
1. The cold open as a beat sheet (rule 5).
2. The set: shape chosen (rule 2), every member named with concept, derived power, prior hosts and current host (rule 1).
3. The MC's kit as a medium with five or more properties, and three escalations each tied to one property (rule 3).
4. How the MC is strongest, by mechanism (a), (b) or both (rule 4), with the cost stated.
5. The war and the enemy in one paragraph.
6. Then, when asked for the full build: world, lore/story, engine, pilot, system-and-origin (explained the way Naruto explains chakra: energy, how powers are gained, cosmic origin, why the hero is here, legendary form, comeback rule, wild form and its trigger and brake, universal weakness, power reading), and two or three alternative world paths.

## Checks before delivering
- The consequence test: choices, relationships and outcomes differ from the closest existing show (name it).
- R1-R4 above, pass or fail with a reason.
- A "never done" claim gets a prior-art search before it's written down.
- Paraphrase only; no names from existing titles; nothing goes to the public repo.
