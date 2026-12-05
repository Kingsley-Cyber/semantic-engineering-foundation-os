---
card: still
title: Still Scene
use_when: the scene has no people or no action—a room, a landscape, an object at rest, or an atmospheric hold
---
# Still Scene

Covers architecture, tabletop still lifes, atmospheric rooms, landscapes, and quiet environmental holds where no character performs or handles props.

## Directing
- **Paint testable stage layout & motivated light:** Anchor spatial layout (`screen-left`, `screen-right`, foreground, midground, background), material surfaces, plausible light-source positions before mood words, recurring visual motifs, ambient weather/dust/steam, and explicit camera framing (`locked-off tripod`, `slow lateral dolly` only when revealing something occluded).
- **Hold tension in stillness without filler drift:** Stillness builds tension when an unanswered question hangs over the space—specify what stays held, which tiny ambient layer may breathe, and whether room tone stays silent so the generator does not invent random motion or music.
- **Turn exclusions into positive presence:** Never append a negative noun dump (`no people, no hands, no rain`); state the scene positively (`an empty sunlit workshop bench`, `dry matte asphalt`).
- **Keep optics steady unless caused:** A still subject under steady light gets stable focus and exposure, with natural light-driven surface texture.

## Rules
1. **Write only what is seen.** State the environment, objects, light, and framing clearly, marking an intentional stillness explicitly as a deliberate hold.
   - Do: "Mark a deliberate hold as a hold."
   - Source: [four-prompt-qualities § Three more rules] (adopt)
2. **Say what you want in positive words.** Express absence through positive visual composition (`an empty room`) rather than negative noun lists that can leak unwanted elements into the frame.
   - Say: "Matte dusty asphalt under diffuse lamplight."
   - Source: [thin-line-anime-failures] (adopt); [thin-line-anime-failures § words in a negative list can leak] (adopt)
3. **Add nothing the request did not ask for.** Keep unrequested people, hands, speech, or handheld wobble out; a fixed camera remains still.
   - Say: "The camera does not move."
   - Source: [causal-capture] (adopt)
4. **No capture response without an event.** Omit focus pulls, exposure shifts, or white-balance drift when nothing in the scene triggers them.
   - Do: "Without the event, leave the response out."
   - Source: [event-conditioned-capture] (adopt)
5. **Surface detail follows the light.** Let directional light and brightness govern visible grain, sheen, and shadow noise rather than applying blanket grain filters or plastic smoothing.
   - Do: "Do not add a grain filter to every realistic scene, and do not use smoothing either."
   - Source: [surface-detail-follows-light] (adopt)
6. **Printed text is not speech.** Clarify when signage, labels, or book titles in a quiet frame are visual text rather than spoken audio.
   - Say: "the printed word NEW is on-screen text, not spoken dialogue"
   - Source: [dialogue-delivery § Seven rules] (adopt)
7. **Count the setting as 0.** Ambient rain, drifting dust, or steady light carries zero action-budget cost.
   - Source: [dropped-actions § How to count] (adopt)
8. **Motivated light, quiet holds & spatial anchors.** Identify plausible light sources before mood adjectives, keep camera locked when no reveal requires motion, and state room landmarks as testable positions.
   - Do: "Identify plausible light source positions before emotional adjectives. Preserve visibility of decisive evidence."
   - Source: [viewer-state-and-information-flow] (adopt); [spatial-blocking-and-stage-map] (adopt)

## Render checks
- The intended view is visible on screen. [four-prompt-qualities]
- Every beat shows a change or a deliberate hold; a requested single shot stays one shot. [four-prompt-qualities]
- No person, hand or speech appears that the prompt did not name. [causal-capture]
- A fixed camera stays fixed. [causal-capture]
- No exposure pumping in steady light. [event-conditioned-capture]
- No uniform grain overlay and no plastic smoothing. [surface-detail-follows-light]
- An excluded thing does not appear because its word was in the prompt. [thin-line-anime-failures]
