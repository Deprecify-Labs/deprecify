# The profile kit

Pictures and words for Deprecify's accounts. The handle is `deprecify` everywhere, and the link is
always https://deprecify.pages.dev. Remake the banners with `python tools/brand_images.py`.

## Where each file goes

| Account | Profile picture | Banner |
|---|---|---|
| X | `../png/deprecify-avatar-400.png` | `x-header-1500x500.png` (Header) |
| LinkedIn company page | `../png/deprecify-avatar-400.png` (Logo) | `linkedin-page-cover-1128x191.png` (Cover image) |
| Your own LinkedIn profile | your photo | `linkedin-profile-banner-1584x396.png` (Background photo) |
| YouTube | `../png/deprecify-avatar-1024.png` | `youtube-banner-2560x1440.jpg` (Banner image) |
| Instagram | `../png/deprecify-avatar-1024.png` | none |
| Email (Outlook or Gmail), Product Hunt | `../png/deprecify-avatar-400.png` | none |
| GitHub organisation | `../png/deprecify-avatar-1024.png` (done) | repository social preview: `website/public/og.jpg` (done) |

Every site cuts the profile picture into a circle; the avatar has room for that. Each banner
keeps its words clear of where the profile picture sits, and the YouTube banner keeps everything
inside the middle 1546 × 423, the part every device shows.

## Words

**Name:** Deprecify. **Company:** Deprecify Labs.

**X bio** (145 of 160 characters):
> Catch API changes before they break your app. Open-source CLI that finds retired AI models and API calls in your code, and fixes the common ones.

**Instagram bio** (132 of 150 characters):
> Catch API changes before they break your app.
> Open-source tool that finds retired AI models in your code, and fixes the common ones.

**LinkedIn tagline** (103 of 120 characters):
> Catch API changes before they break your app. Open source, for Python, JavaScript, TypeScript and Java.

**About** (LinkedIn page and YouTube channel description):
> AI models and APIs are retired all the time: OpenAI, Google, Anthropic, Stripe, AWS and others
> announce shutdown dates, and code that still calls them stops working on that day.
>
> Deprecify is a free, open-source command-line tool that finds those calls in your code and
> shows how long you have. For the common cases it rewrites the code and runs your tests to check
> the change. It knows 153 announced deprecations from 19 providers, and checks offline.
>
> pipx install deprecify
> https://deprecify.pages.dev · https://github.com/Deprecify-Labs/deprecify

**LinkedIn page details:** industry Software Development, size 0–1 employees, website
https://deprecify.pages.dev.

Update the numbers in the About text when they change; the website's are in
`website/src/config.ts`.
