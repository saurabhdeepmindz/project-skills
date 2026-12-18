# Review comments (screen-mockups v1.0)

Reviewers comment on the screens themselves. On every screen page the toolbar has **Review comments**; the panel lets a
reviewer type a comment or record it, pin it to a spot on the screen, and follow it to Done.

## What a reviewer can do

| | |
|---|---|
| Sign in | once per browser: name + the review passcode (one passcode for the customer, one for the delivery team) |
| Add a comment | typed, spoken (recorded in the browser, up to 4 minutes) or both; saved with the screen, device size, view inside the screen (e.g. `view/DLR-0001`), role |
| Pin | click the spot on the screen; the pin shows on that device size and view, numbered like the comment |
| Convert to English | turns the recording into English text - Hindi (or any language) is translated, English is written out. The recording always stays and can be played again |
| Make clearer | suggests clear wording for the typed text or the converted text; the reviewer edits and accepts it; the original wording stays one click away |
| Status | Open -> **Incorporated** (delivery team, with a note on what changed) -> **Done** (customer, after checking), or **Reopened** (customer, with the reason). Every change is kept in History |
| Register | `review-comments.html`: every comment of every screen, filters by status / screen / text, CSV download, each row opens the screen with the comment |

Only the author edits or deletes a comment, and only while it is open. A comment is never removed after it is incorporated.

## How it works

- The pages call `/api/review` on the same site: `assets/review-api/api/review.js`, a Vercel serverless function
  installed into the site with `python3 $S/install_review_api.py <site root>` (copies `api/review.js`, adds
  `@vercel/blob` to `package.json`).
- Storage: a **private** Vercel Blob store. One JSON file per comment (`review/<project>/comments/<screen>/<id>.json`) and
  one file per recording (`review/<project>/audio/...`). Recordings are served only through the function, after sign-in.
- Convert to English: OpenAI audio translations (`whisper-1`). Make clearer: OpenAI chat (`gpt-4o-mini`), or Anthropic
  with `CLARIFY_PROVIDER=anthropic`. The keys stay in Vercel's settings, never in the pages. Each conversion costs a
  small amount per minute of audio; the customer should know recordings are processed by that provider.
- Opened from disk or offline, the screens work; the panel says the review service is needed.

## Set-up (once per site)

1. **Install the function**: `python3 $S/install_review_api.py <site root>`. The site must be deployed with the Vercel
   CLI (`vercel deploy --prod`) or from Git - a folder dropped into the dashboard has no functions.
2. **Create the store**: Vercel dashboard -> the project -> **Storage** -> **Create** -> **Blob** -> access **Private**
   -> name it (e.g. `<project>-review`) -> **Connect** to the project for Production (and Preview). Vercel adds
   `BLOB_READ_WRITE_TOKEN` to the project.
3. **Environment variables** (project -> Settings -> Environment Variables, Production):

   | Name | Value |
   |---|---|
   | `REVIEW_KEY_CUSTOMER` | the passcode the customer's reviewers use |
   | `REVIEW_KEY_TEAM` | the passcode the delivery team uses (marks Incorporated) |
   | `OPENAI_API_KEY` | key for Convert to English and Make clearer |
   | `SPEECH_MODEL`, `CLARIFY_MODEL` | optional - defaults `whisper-1`, `gpt-4o-mini` |
   | `CLARIFY_PROVIDER`, `ANTHROPIC_API_KEY` | optional - `anthropic` to use Claude for Make clearer (`CLARIFY_MODEL` then required) |

4. **Deploy again** (variables apply to new deployments), open a screen, sign in with each passcode, add a test comment.
5. Removing the Vercel project removes its variables and the store connection - the store itself and its comments
   stay until the store is deleted; reconnect it and set the variables again.

## Try it locally

```bash
REVIEW_LOCAL_DIR=/tmp/review REVIEW_KEY_CUSTOMER=c1 REVIEW_KEY_TEAM=t1 REVIEW_AI_MOCK=1 \
  node $S/review_dev_server.js <site root> 8790        # http://localhost:8790/wireframes/...
```

Comments go to `REVIEW_LOCAL_DIR`; `REVIEW_AI_MOCK=1` returns canned text instead of calling the AI services.

## Taking the comments into the next run

Download the CSV from the register (or read the store). Each comment names its screen, device, view and status. Fix
the screen, then mark the comment Incorporated with a one-line note; the customer marks it Done. Comments that change
a requirement go into the FRD through its own process (a session, a query or an open issue).
