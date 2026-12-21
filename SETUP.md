# Install the Crime 101 profile

1. Extract this archive and copy its contents, including the hidden .github directory, into the root of your existing public Yashabhi0/Yashabhi0 repository. Preserve unrelated files and back up the current README.
2. Commit and push the new README, assets, script and workflow to the default branch.
3. In the profile repository's Actions tab, choose Update profile artwork and Run workflow. The workflow uses GitHub's built-in token; no personal access token should be necessary for public contribution data.
4. If the workflow cannot commit, confirm repository Settings > Actions > General allows read/write workflow permissions and that branch protection permits the workflow's commit. Do not disable organization security rules.
5. The initial SVG intentionally shows dashes until the first successful update; no numbers are fabricated. The graph uses GitHub's reported rolling-year contribution data and an illustrated animated car. SVG animation support may vary by browser/GitHub image rendering.
6. The banner is generated fan art inspired by Crime 101; it is not official artwork and implies no endorsement.

To render all assets offline: python scripts/build_profile.py --offline
To refresh data locally: provide a GitHub token as the GITHUB_TOKEN environment variable and run python scripts/build_profile.py. Never put a token in the repository.
