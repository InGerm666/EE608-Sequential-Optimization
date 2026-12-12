# 06 · Interpolation — does interpolating once before trial 4 save trials?

## Prompt

Before trial 4, linearly interpolate J at half-grid points between the three real starts (inside their range only), add them to the GP with lower weight, then freeze them. Later rounds add real measurements only. Compare GP-LCB with and without this step on the same starts: show one example path, and a bar chart of paired outcomes (faster / tied / slower) per condition.

## Check

- [ ] Virtual points are created once and never change.
- [ ] Virtual points are not counted as trials, hits or recommendations.
- [ ] Ties and slower cases are shown, not dropped.
