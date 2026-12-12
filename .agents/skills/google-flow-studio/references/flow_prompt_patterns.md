# Google Flow Prompt Patterns (Veo / Imagen Web UI)

Use this guide when writing prompts for `https://flow.google.com/` (`Text to Video`, `Frames to Video`, and `Ingredients to Video`).

## 1. Prompt Formula (5-Part Structure)

Write Google Flow video prompts in **clear, concrete English** following this order:

1. **Shot & Camera:** Framing + movement (`Medium vertical shot, slow dolly-in`, `Eye-level handheld close-up, subtle push-in`, `Low-angle tracking shot`).
2. **Subject & Consistency Anchor:** Exact appearance, age, outfit, materials, colors repeated verbatim across scenes (`A friendly male dog groomer in his late 20s wearing a dark navy apron over a white t-shirt, holding a fluffy apricot Pomeranian`).
3. **Action & Beat:** Single clear physical action within 5-8 seconds (`gently brushing the damp fur with a slicker brush while the dog wags its tail calmly`).
4. **Environment & Props:** Grounded background that stays consistent (`bright modern grooming salon with warm oak shelves, shampoo bottles, soft tiled wall`).
5. **Lighting, Mood & Texture:** (`natural diffused daylight, crisp 35mm realism, shallow depth of field, warm clean color palette, no text or watermarks`).

> **Rule of One Action per Clip:** Never ask Veo to perform 3 unrelated plot twists in one 6-second generation. Split each beat into its own clip and assemble the pace in HyperFrames.

## 2. Mode Selection

| Need | Google Flow Mode | Why |
|---|---|---|
| B-roll or standalone scenes | `Text to Video` | Fastest path for distinct visual moments |
| Seamless transformation / before-and-after | `Frames to Video` (Start + End frame) | Pins identity at frame 0 and target state at the end |
| Same character / product across multiple scenes | `Ingredients to Video` (or reference image) | Prevents face/product drift between clips |

## 3. Continuity Lock Template

When generating a multi-clip sequence (e.g. Hook -> Step 1 -> Step 2 -> Reveal):
- Keep a **shared anchor block** unchanged across all scene prompts:
  - Subject descriptor
  - Wardrobe / product color & shape
  - Room / location lighting
- Vary **only** the camera framing and the single action per scene.
- Explicitly add `no on-screen text, no captions, no watermarks` so HyperFrames handles all typography cleanly in post-production.

## 4. Credit Hygiene

- Start with `x1` output per prompt unless the user asks for multiple takes.
- Always inspect the thumbnail/preview in the project grid via screenshot before downloading or regenerating.
