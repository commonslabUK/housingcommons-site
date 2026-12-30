# Stroud Housing Commons website

The website of Stroud Housing Commons, a community land trust in Stroud. **Draft: not yet launched.** While the draft notice in Site settings has text, every page carries it and search engines are asked not to list the site.

## Editing the site (no coding needed)

Everything an editor needs is in **Pages CMS**: https://app.pagescms.org. Sign in, open this project, and pick a page from the menu on the left. There is one form for each page, laid out in the order the page reads, and one for **Site settings**.

Saving makes a change in this repository, and GitHub rebuilds and republishes the site in about a minute.

In any text box:

| Type | To get |
|---|---|
| `**word**` | bold |
| `*word*` | emphasis. In the home-page headline and the large quotations it shows in red. |
| `[link text](finance.html)` | a link to another page, or to any web address |
| a blank line | a new paragraph, in the longer text boxes |
| `{email}` `{reviewed}` `{name}` `{legal_name}` `{legal_form}` `{press_contact}` | that fact from Site settings |

Typed quotation marks and apostrophes are curled automatically.

- **"To confirm" notes.** The legal form, contact email, press contact and the list of people show a highlighted "To confirm" note on the site until they are filled in. The first three are in Site settings. People are on the About page.
- **Pictures and diagrams** are drawn by the site. Where a card has a picture or an icon, its form offers the choices. Lists that belong to a drawing have a fixed length: the six steps, the three floors of the finance house, the four layers.
- **Numbers that move a drawing.** The rent bar on the tenants page and the two bars on the working-model page follow the numbers in their forms. Change the words beside them to match.
- **The draft notice** is in Site settings. Clear it at launch: the strip goes, and search engines may list the site.

Four things the forms do not reach:

- the home-page film, its poster and its captions (`src/assets/a-home-for-generations.*`);
- the pictures and timing of the model street film (`src/assets/how-the-commons-works.html`) and the still shown before it plays (the `.jpg` beside it). Its captions and labels are in the How it works form;
- the figures behind the lines on the buying-plan chart (`PACE` in `src/assets/site.js`). The table under the chart is in the form, so keep the two in step;
- a few words inside that chart and on the press page's copy buttons (same file).

### Who can edit

Whoever manages the project in Pages CMS signs in with GitHub, and can invite other editors by email from the project's *Collaborators* page. Invited editors sign in with that email address and do not need a GitHub account.

## Collecting comments from the team

Adding `?review` to the address of any page opens **review mode**: the same site with a comment panel from [Hypothesis](https://web.hypothes.is) beside it. Links carry it from page to page, and *Leave review mode* in the strip at the top ends it. Nobody using the ordinary address sees the panel or contacts Hypothesis.

Use it with a private Hypothesis group. `?review=GROUP`, where GROUP is the short code in the group's own address (`hypothes.is/groups/GROUP/name`), opens the panel on that group.

- Each reviewer needs a free Hypothesis account and must join the group first, using its invitation link.
- Anyone who has the group's link or code can join it. Send it to the team directly, and keep it out of this repository, which is public.
- Someone who is not signed in, or not in the group, sees "Group unavailable". Anything they post to Public can be read by anyone.
- Comments attach to words. If those words change, the comment is kept but moves to a separate list in the panel, so collect a round of comments before editing.
- To take comments away, use Share, then Export, in the panel. It exports one page at a time.

The notice in the strip is in Site settings ("Review mode notice"). Clearing it switches review mode off.

## Rules for the wording

The site explains the organisation and how it is designed to be financed. It must not invite or induce anyone to invest: that would be a financial promotion, which the law restricts. This is a working reading, not legal advice. Keep to these rules when editing.

- **No rates.** No rate of return, starting rate, share interest rate, yield or example payout for any instrument. Figures about housing (rents, costs, homes, pace) are fine.
- **No comparisons** with annuities, savings accounts or other investments.
- **No call to invest.** No "invest", "apply", "register your interest in investing", forms asking for amounts, or deadlines. Contact routes are general.
- **Status with every instrument.** Wherever a way of financing the homes is described, its status ("No offer open", "In design, under legal review") appears with it, and unsettled terms use "would".
- **Risks next to the description**, in plain words, on the same page.
- **No "guaranteed", "safe" or "secure income".**
- **No pension route.** Pensions are not mentioned as a way in.
- **"Tontine" only as history.** The design described here is not one.
- **The technical pack goes on request only,** to institutions and professional advisers, one to one. Rates and projections of returns live there, not here.
- **Gifts and grants** are not investments and can be asked for openly. The organisation is not called a charity until HMRC recognises it as one, and never a "registered charity": a charitable community benefit society does not register with the Charity Commission.

`python build.py --check` lists wording that may break these rules, and any content the forms cannot reach. It is a word list, not a legal check. The same list appears in the summary of each build on GitHub.

Before launch: fill in the "To confirm" facts, have a solicitor read the finance, working model and important information pages, check the figures against the current model, then clear the draft notice.

### Voice

- **A commons, not a landlord.** Do not call the organisation a landlord. People who rent a commons home are tenants and part of the commons, with rights and responsibilities.
- **Homes first, and not only homes.** The commons buys houses, and will also buy shops and community spaces.
- **Plain words.** Say "houses", "terraces and semis". Go easy on "ordinary".

## How it's built

| Path | What it is |
|---|---|
| `content/*.yml` | The words, one file for each page plus `site.yml` for shared facts, page names and small labels. Pages CMS edits these. |
| `.pages.yml` | The Pages CMS forms. Every key in `content/` has a field here. |
| `src/pages/*.html` | The structure of each page, with placeholders for the words and pictures. |
| `src/parts/*.html` | Pieces shared between pages: a card, a status chip, a section heading. |
| `src/layout.html` | Header, footer and the legal line shown on every page. |
| `src/assets/` | `site.css`, `site.js` (the films' play buttons, the buying-plan chart, the menu, the copy buttons) and the two films. |
| `art.py` | Draws the home-page scene, page illustrations and icons as SVG at build time, in pen and wash. |
| `src/logo.svg` | The logo, placed in the header and footer by the build. |
| `build.py` | Assembles `public/`. The template syntax is described at the top of the file. |
| `.github/workflows/build.yml` | Builds and publishes to GitHub Pages after every change on `main`. |
| `public/` | Generated, and not kept in the repository. |

To build on your own computer you need Python 3.10 or later:

```
pip install -r requirements.txt
python build.py
python preview.py
```

`preview.py` serves `public/` at http://127.0.0.1:4173 and supports seeking in the film.

The site is four layers of increasing depth (the idea, how it works, the finance, the working model) plus pages for tenants, supporters, the press, about and important information. The layers are drawn as the floors of a house, which doubles as the navigation between them. Links between pages are relative, so the site works at any address.

To add a field: add the key to the content file, a placeholder to the page in `src/pages/`, and a field to `.pages.yml`. `python build.py --check` says if the third step was missed.

## Design

- **Look.** Full-width colour bands, mostly pale, with dark green kept for the footer and one key section on a page. A coloured front door is the recurring motif. Fraunces headings and Atkinson Hyperlegible Next text; the heading font, its weight, spacing and size are four settings at the top of `site.css`.
- **Light and dark.** The site opens light whatever the device is set to. The round button in the header switches to a dark version and back, and the choice is remembered on that device.
- **Drawing style.** Pen and wash: each thing is painted in loose flat colour, then drawn over in ink one stroke at a time, so lines bow and cross at the corners as they do by hand. `art.py` builds every picture from the same parts (`stroke`, `wash`, `window`, `door`, `tree`, `person`), so a new picture matches the rest. Pictures keep their colours on the dark site.
- **The logo** is the hillside terrace beside the name: one drawing, in one colour. `{{art:mark}}` places `src/logo.svg` in the header and footer in the colour of the text around it, and `src/assets/favicon.svg` is the browser-tab icon. To change the logo, replace those two files.
- **Pictures in pages.** `{{art:hero}}`, `{{scene:1}}` to `{{scene:6}}`, `{{spot:key}}`, `{{icon:home}}` and so on; `art.py` lists the names. `{{house:mini}}` places the four-floor navigation in a layer page's heading.
- **Diagrams** are HTML and CSS, so they reflow on a phone and follow the theme. Each one that is not to scale says so in its caption.
- **A home for generations** plays on request at `index.html#film`. The animation uses a temporary synthetic guide voice.
- **How the commons works** plays on request at `how-it-works.html#film`. It is a lit model of a street, drawn in the browser by one page of code (`src/assets/how-the-commons-works.html`), silent, with captions. The page loads it when its picture is pressed, and the build writes its words in from the How it works form. On a narrow screen the captions sit under the picture. Opened by itself, `?t=20` shows the frame at 20 seconds.
- Pictures and diagrams follow the wording rules above: they show no rates, and every instrument carries its status.

### Colours: Daylight green

Chosen on 14 December 2026 from six colourways tried on the real site. The palette is a brand decision: ask before changing it.

Colours are named by the job they do, in `src/assets/site.css` and `art.py` alike:

| Role | Colour | Used for |
|---|---|---|
| anchor | bottle green `#06372A` | footer, the cellar floor, the one dark band on a page |
| mid | green `#006850` | the finance band and floor |
| door | brick red `#B4381F` | front doors, emphasis, the hero button |
| sun | apricot `#F9B281` | the sun, the film band, the attic floor, buttons on dark |
| soft | sage `#D6E7D2` | the "How it works" band and floor |
| ground | meadow green `#397949` | hills and footings |
| hero sky | pale aqua `#D3E9E3` | the home-page scene, which stays a daylight print in the dark theme too |

Status chips and the three chart lines keep their own colours, because they carry meaning. The chart colours were validated on the dark theme's surface (`#122F26`).
