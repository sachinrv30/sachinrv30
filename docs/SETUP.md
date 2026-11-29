# Setup

Nothing here pushes to GitHub for you. Every command is yours to run and review.

## 1. Check that the profile repository exists

Open <https://github.com/sachinrv30/sachinrv30>.

- If it returns 404, create a **public** repository named exactly `sachinrv30`.
  GitHub only shows a profile README from a public repo whose name matches your
  username.
- If it exists, back up its current state before changing anything (step 2).

## 2. Clone and branch

```bash
git clone https://github.com/sachinrv30/sachinrv30.git
cd sachinrv30

# Preserve whatever is there today
git switch -c backup/pre-redesign
git push -u origin backup/pre-redesign

# Do the work on a dedicated branch
git switch main
git switch -c profile-redesign
```

For a brand-new empty repository, skip the backup branch.

## 3. Add the files

Copy everything from this package into the repository root, keeping the folder
layout. If a `README.md` already exists, read it first and keep anything you still
want.

```bash
git status
```

## 4. Preview before committing

1. Open `README.md` in an editor with Markdown preview.
2. Open each file in `assets/` in a browser to see the animation.
3. The snake image will show as broken until step 7. That is expected.

## 5. Regenerate assets (optional)

Only needed after editing `scripts/build_assets.py`.

```bash
python3 scripts/build_assets.py
```

## 6. Commit, push the branch, and open a pull request

```bash
git add .
git commit -m "feat: redesign profile with SVG identity and automation"
git push -u origin profile-redesign
```

Open a pull request on GitHub. The **README checks** workflow runs on it. Merge when
it passes. Do not force-push.

## 7. Run the snake workflow

The workflow starts automatically on the first push to `main` that changes it. If it
does not:

1. Open the **Actions** tab.
2. Select **Generate contribution snake**.
3. Choose **Run workflow** on `main`.

When it finishes, an `output` branch exists containing `github-snake.svg` and
`github-snake-dark.svg`. Reload your profile to see the snake.

## 8. Settings to confirm

| Where | Check |
| :-- | :-- |
| Repository, Actions, General | Actions are allowed |
| Repository, Actions, General, Workflow permissions | Default is fine. The snake job requests `contents: write` itself. If an organization policy blocks that, switch to read and write. |
| Repository visibility | Public |

## 9. Add verified links

Open `README.md`, find the commented block under the GitHub button, replace the
placeholders with real URLs, and uncomment only the ones you can verify.

## Verification checklist

- [ ] Profile page shows the README on `github.com/sachinrv30`
- [ ] Hero animates in the browser and is static with reduced motion enabled
- [ ] Stack and focus panels are readable on a phone width
- [ ] Both GitHub themes look correct, including the snake
- [ ] **README checks** workflow is green
- [ ] **Generate contribution snake** workflow is green and `output` branch exists
