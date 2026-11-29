# Maintenance

## Change the stack, focus areas, or buttons

1. Edit the `CONFIG` section or the relevant asset generator function in `scripts/build_assets.py`.
2. Run `python3 scripts/build_assets.py`.
3. Commit the updated files in `assets/`.

The generator creates the animated and static ticker variants and the four visual
project cards as well as the hero, focus, stack, divider, social, and footer assets.

CI fails if the committed SVGs do not match what the script produces, so the script
stays the source of truth.

### Promote a technology

A chip is filled when a public repository uses it. After a project demonstrates it,
change its flag from `False` to `True`. Remove chips you no longer want to claim.

## Update the selected work cards

Edit the project card definitions in `scripts/build_assets.py` and the linked card
markup in `README.md` together. Keep descriptions grounded in the target repository
README, verify every repository URL, and run the asset generator after changing a
card. Do not add project metrics or capabilities unless the repository proves them.

## Snake workflow

- Runs daily and on manual dispatch.
- Publishes to a branch named `output`. That branch is rewritten on every run by
  design. It holds only generated images, so the history is disposable. Never put
  anything else on it.
- GitHub pauses scheduled workflows in a repository with no activity for 60 days.
  If the snake stops updating, open the Actions tab and re-enable the workflow.

## Checks

| Workflow | Runs | Purpose |
| :-- | :-- | :-- |
| README checks | Pull requests, pushes to `main`, weekly | Markdown lint, SVG validity and size, generated-asset sync, link check |
| Generate contribution snake | Daily, manual | Builds the contribution graph |

The link check skips LinkedIn because it blocks automated requests.

## Dependencies

Actions are pinned to major versions and Dependabot proposes updates weekly. For a
stricter posture, pin each action to a full commit SHA when you review those pull
requests.

## Adding analytics later

Add stats only when the numbers help. Prefer a self-hosted or Actions-generated
image over a public third-party endpoint, and give any widget the same dimensions as
the existing panels. Do not make analytics the main attraction.

## Before every change to the hero

1. Keep `hero.svg` and `hero-static.svg` in step. The script builds both.
2. Keep each SVG under 50 KB.
3. Check `prefers-reduced-motion` still stops the animation.
