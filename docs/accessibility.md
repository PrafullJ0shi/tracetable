# Accessibility notes

- Semantic table: `th scope="col"` and `scope="row"`; each input has a label such as "Step 4, line 3, value of total after the step".
- Wrong cells have `aria-invalid="true"`, the word "wrong" appended to the label, a visible "wrong" text and an outline. Colour is never the only signal.
- Feedback is in a `role="status"` live region; focus moves to the first wrong cell.
- Skip link, visible 3px focus ring, controls at least 44px tall, text starts at 18px (16px on narrow screens).
- Follows the system light/dark preference. No animation.
- Horizontal scroll area for wide tables is keyboard-focusable.
- Not yet tested with a physical screen reader; see the roadmap.
