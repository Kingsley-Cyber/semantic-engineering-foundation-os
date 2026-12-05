---
card: ugc-capture
title: Phone, Webcam and Security-Camera Look
use_when: the request wants a realistic phone, creator UGC, webcam, POV chest-mount, or CCTV recording
---
# Phone, Webcam and Security-Camera Look

Overlay card for captured-not-generated camera realism: physical rig behavior, optics, exposure/focus responses, and light-driven surface texture. Pair with `cards/hands-object.md` or `cards/acting-dialogue.md`.

## Directing
- **Derive camera behavior from the physical rig:** Name how the device is supported first (`chest-mounted phone pitched down`, `phone propped on a tabletop stand`, `fixed high corner CCTV`, `front-facing handheld selfie`). A tripod or wall mount has zero handheld sway; a chest rig sways subtly with breathing and leaves both hands free to manipulate props; a one-handed selfie occupies one hand!
- **Phone optics & audio authenticity:** Real phones shoot in **deep focus without heavy fake cinema bokeh**, under available location light (window key, store fluorescents—no 3-point studio rig), with slight framing imperfection and **close on-device mic room tone with zero background music** (music screams `"produced ad"`).
- **Event-driven optics, never random "UGC grunge":** Trigger focus or exposure shifts *only* when something crosses depth or brightness changes—and let autofocus settle cleanly once rather than hunting endlessly.
- **Light reveals positive microtexture:** Name real surface microtexture positively (pores, subtly uneven skin tone, T-zone-only sheen, knuckle creases, canvas weave, fur clumping) grounded in directional light rather than slapping fake grain overlays or plastic skin smoothing onto the scene.

## Rules
1. **The rig causes the look.** Name the capture device and support first so motion behavior matches physical reality—breathing sway on a body rig, dead-still framing on a fixed mount.
   - Say: "Chest-mounted phone, the view sways gently with the wearer's breathing; focus settles once when the flap comes close to the lens."
   - Do: "A fixed security camera gets no handheld shake."
   - Source: [causal-capture] (adopt)
2. **No cause, no artifact.** Include motion blur, focus pull, exposure shift, or noise only when a scene event physically causes it; `"authentic UGC"` alone is not a cause.
   - Say: "The camera does not move."
   - Source: [causal-capture] (adopt); [causal-capture § Refinements from] (adopt)
3. **Keep the hands free.** Choose a rig (chest mount, tabletop stand, second operator) that leaves both hands available whenever bimanual object work is required, pitched to frame the outcome clearly.
   - Say: "Chest-mounted phone, pitched down toward the counter."
   - Source: [camera-sees-the-outcome] (adopt); [persistent-hand-identity § Refinements from] (adopt)
4. **Each camera response has its event.** Tie refocus to depth change, exposure adaptation to brightness change, and motion blur or rolling-shutter skew only to rapid movement.
   - Say: "The flap rises toward the phone and the focus settles once as it comes close. The window light stays steady."
   - Source: [event-conditioned-capture] (adopt)
5. **Focus settles; real phones keep deep focus and room-tone audio.** Direct a single crisp settle when an object approaches the lens; default real phone UGC to deep focus without heavy bokeh and close on-device room tone without background music.
   - Do: "Specify the wanted visibility first, then choose optics that can give it."
   - Source: [event-conditioned-capture § Refinements from] (adopt); [event-motivated-behavior § Correction: deep focus] (try); [civilian-register-and-schedule] (adopt)
6. **One chain: event, behaviour, capture response.** Connect physical action, human attention, and optical response into one coherent causal moment.
   - Source: [event-motivated-behavior § The chain] (try)
7. **Surface detail follows the light.** Ground skin sheen, creases, weave, and shadow noise in the directional quality and level of light rather than synthetic grain overlays or beauty smoothing.
   - Say: "Soft window light from the side; knuckle creases and canvas weave stay visible; the skin keeps a natural sheen."
   - Say: "Dim light shows less surface detail and more sensor noise."
   - Source: [surface-detail-follows-light] (adopt)
8. **A near hand looks bigger; it is not deformed.** Frame wide-angle foreshortening as normal perspective near the lens while keeping five-finger hand anatomy intact.
   - Say: "its fingers and wrist keep normal proportions."
   - Source: [projection-not-anatomy] (adopt)
9. **What never to add.** Avoid blanket grain overlays, plastic skin smoothing, unmotivated shake on fixed mounts, or negative-list noun dumps; state the clean optical behavior positively.
   - Do: "Describe the wanted surface in positive words; do not list unwanted surfaces in a negative list."
   - Source: [causal-capture] (adopt); [event-conditioned-capture] (adopt); [thin-line-anime-failures § words in a negative list can leak] (adopt)

## Render checks
- Camera movement matches the rig named in the prompt; a fixed camera stays fixed. [causal-capture]
- A focus change happens near a depth change, and settles. [event-conditioned-capture]
- No exposure pumping in steady light; no wobble on a slow shot. [event-conditioned-capture]
- Fast motion shows some blur. [event-conditioned-capture]
- No uniform grain overlay and no plastic smoothing. [surface-detail-follows-light]
- Skin and material texture agree with the light; dim scenes are noisier and less detailed. [surface-detail-follows-light]
- The near hand is larger but has five normal fingers and a normal wrist. [projection-not-anatomy]
- Both hands stay visible for the action and none holds the phone, unless the request said so. [camera-sees-the-outcome]
- A fixed-camera control: focus does not hunt, brightness does not change, a modest even loss of detail only. [security-camera-negative-control]
