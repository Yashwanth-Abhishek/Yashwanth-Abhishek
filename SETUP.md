# Crime 101 profile — cinematic edition (V2)

1. Extract the ZIP into a temporary directory, then copy all contents (including hidden .github and all assets) into the root of the existing public Yashabhi0/Yashabhi0 repo. Replace README.md, scripts/build_profile.py and .github/workflows/update-profile.yml. Do not delete unrelated repository files.
2. Commit and push to the default branch. Your previous assets can remain; the new README references only v2 assets.
3. Open Actions > Update profile artwork > Run workflow. The workflow fetches GitHub data and updates assets/v2-activity.svg; it does not modify the cinematic PNGs.
4. The initial graph contains an exact public-calendar snapshot from Dec 21, 2026 (212 contributions, 49 active days, 3 longest-streak days, 30 public repositories). It will update after a successful run. No token is needed beyond GitHub Actions' built-in token for public data.
5. To edit static artwork: run python scripts/build_profile.py --static to rebuild editable SVG source in design/, then export each to assets/ with Inkscape as a PNG of the same basename. Photo crops are in assets/art/. The hero/footer JPGs are slices of the approved concept. The activity generator is standard-library only.
6. All project images are clickable; accessible alt text is supplied. The profile README is image-driven, not a website, so GitHub still controls outer margins, navigation and theme. Animation may be paused by reduced motion or browser settings.
7. This is original generated fan art; the artwork is not official film promotional material and implies no endorsement.

Test locally without fetching data: python scripts/build_profile.py --offline
