# Public help and privacy pages

[Support](https://lucascardoso1.github.io/third-and-manageable-website/support/), [account deletion](https://lucascardoso1.github.io/third-and-manageable-website/account-deletion/), [privacy](https://lucascardoso1.github.io/third-and-manageable-website/privacy/) and [terms](https://lucascardoso1.github.io/third-and-manageable-website/terms/) are static exports of the four routes in [website PR #1](https://github.com/ericthirdandmanageable-tech/third-and-manageable-website/pull/1). The project homepage here also opens Support. Other website links go to the original website.

The source branch is `pages-source`. Run `npm ci` with Node 24, then `node build-pages.mjs`. The command prints the path to a new export directory. Run `python3 verify-pages.py PATH_TO_EXPORT` to check the email links and the privacy notice.

Only the contents of the export directory, including `.nojekyll`, belong at the root of the `gh-pages` branch of this fork. After deployment, run `python3 verify-pages.py` without arguments to check the public URLs. This check sends no email. The export contains no sign-in flow, recovery callback, review form or server endpoints.
