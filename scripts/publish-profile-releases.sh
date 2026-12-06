#!/usr/bin/env bash
set -euo pipefail

git config user.name 'github-actions[bot]'
git config user.email '41898282+github-actions[bot]@users.noreply.github.com'

# The scheduled and release-triggered jobs may both update main.
for attempt in 1 2 3; do
  git fetch --no-tags origin refs/heads/main
  git switch --detach FETCH_HEAD
  python3 scripts/update-profile-releases.py

  if git diff --quiet -- profile/README.md; then
    exit 0
  fi

  git add -- profile/README.md
  git commit -m 'Update release notes on the organization profile'
  if git push origin HEAD:refs/heads/main; then
    exit 0
  fi
done

echo 'Could not publish the updated organization profile.' >&2
exit 1
