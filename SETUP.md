# Neural Atelier — install and maintain

This package is customized for **Balkis Haj Harrouchi** using the experience and links in the supplied profile. It contains original SVG artwork, a readable Markdown profile, and an automated contribution landscape. No external badge or image service is required.

## Install

1. Extract the ZIP. In your public GitHub profile repository (the repository named exactly after your GitHub username), create a branch and back up the existing README. Copy the contents of this folder to that repository's root, including the hidden `.github` directory.
2. Merge after reviewing the README's appearance. Make sure all `assets/` paths and the `.github/workflows/update-profile.yml` file exist.
3. Under **Actions**, select **Update contribution landscape**, then **Run workflow** on the default branch. The initial graphic deliberately displays a pending state until the first successful run. The included daily schedule will then keep it updated.
4. If GitHub Actions cannot push, review **Settings → Actions → General → Workflow permissions** and repository branch rules. The job requests `contents: write`; do not weaken branch protection just for the README. Adjust the workflow to use your normal PR process if direct pushes are prohibited.
5. The workflow requests the authenticated API's contribution calendar for the repository owner. It uses the repository's built-in token by default. If the API rejects that token, add an optional `PROFILE_READ_TOKEN` Actions secret with the minimum required read access. Review which aggregate contribution counts the token exposes before publishing; do not grant broad repository write access to a read token.
6. Keep the email/portfolio/LinkedIn links current. Never commit tokens. The contribution image is public, including daily totals and dates.

GitHub profile READMEs are static sanitized Markdown, so the visual experience uses SVG images and standard Markdown links, not page CSS or JavaScript. The hero's satellite animation is subtle and may be static in certain renderers; it is not necessary for understanding the content. The same dark, framed image artwork is designed to sit on both GitHub themes, while the native text adapts to GitHub's theme.

## Maintenance

- Edit `README.md` for biography, projects, links and skills.
- Edit `scripts/design.py` to change the visual identity and regenerate static SVGs with `python3 scripts/design.py`. It uses Python's standard library only.
- Edit `scripts/contribution_city.py` to revise the city visualization. During a normal run, it requires `GH_TOKEN` and `GITHUB_LOGIN`. The program refuses to publish incomplete calendars and replaces the existing asset only after a complete render.
- For a local design demo (not actual statistics), run `python3 scripts/contribution_city.py --demo`; it saves to a separate file and visibly labels the image as illustrative.
- The file `assets/emblem.svg` is a geometric **abstract** emblem. It is not a personalized portrait. A real portrait can be created from a photo later. It isn't currently used as the GitHub account avatar.

## Notes on activity

Each active day becomes one building, the color encodes a count band and height uses a logarithmic scale so large outliers remain legible. The counts come from GitHub's contribution calendar and may include different kinds of contribution events, not just commits. They reflect visibility and permissions of the API token. A failed run preserves the most recently committed valid data.

The profile has not been uploaded to GitHub; installation is a separate action.
