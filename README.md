# Naeem & Zahra — Wedding Invitation

A personalised digital wedding invitation (in the style of the Invitely invite you received),
built as a single static page — no framework, no build step, free to host.

## Files

| File | Purpose |
|---|---|
| `index.html` | The invitation itself. All design + logic in one file. |
| `admin.html` | Private helper page: generates a personalised link + WhatsApp message per guest. **Don't share this link with guests.** |
| `assets/ring.webp` | The ruby signet-ring artwork (names digitally removed; yours overlay as live text — edit them in the `.gnames` markup/CSS). |
| `assets/paper.jpg`, `assets/corner-*.webp` | Parchment texture and corner foliage artwork. |
| `assets/music.mp3` | *(optional — add yourself)* background audio for the Music button. |
| `assets/KanzalMarjaan.woff2` | *(optional — add yourself)* the Kanz al-Marjaan font; the page uses it automatically if present, otherwise falls back to similar Google fonts. |

## Deploy (pick one — all free)

**Vercel (like the invite you received):**
1. Go to <https://vercel.com/new>, sign in.
2. Drag-and-drop this `naeem-zahra-wedding` folder (or push it to GitHub and import).
3. You get a URL like `https://naeem-zahra.vercel.app`.

**Netlify:** drag the folder onto <https://app.netlify.com/drop>.

**GitHub Pages:** push to a repo → Settings → Pages → deploy from branch.

## Before sharing — edit `CONFIG` at the top of the `<script>` in `index.html`

- `whatsapp`: the number that receives RSVPs — set to `923433023327`.
- `events[*].start/end`, `time`, `whenText`: all events are set to 8:30 PM (confirmed); edit here if a time ever changes.
- `venue` / `mapQuery`: check the Google-Maps search text opens the right place.
- `salaamsMen` / `salaamsLadies`: family names for the salaams section.
- Arabic/Urdu spellings in the hero (`index.html`, "names" block): confirm
  نعيم / زهرة and the fathers' lines are spelled the way your family writes them.

## Per-guest personalised links

Open `admin.html` in your browser (locally or on the deployed site), enter the guest
name and how many ladies/gents are invited to each event, and copy the generated
link + WhatsApp message. Setting both counts to 0 hides that event from that guest.

Links look like `https://your-site/?i=eyJuIjoi...` — the guest data is encoded in the
link itself, so there is no database to manage.

Opening the plain URL with no `?i=` shows a generic invitation ("Our beloved family
& friends", no counts) — fine for group broadcasts.

## RSVP collection

By default, when a guest taps **Send Reply** a pre-filled WhatsApp message opens with
their per-event accept/decline and guest counts — they just press send. Replies are
also remembered in their browser so they can update them later.

### Recommended: Firebase guest book (central RSVP database, free)

With Firebase configured, **Send Reply** saves straight into a Cloud Firestore
database (no WhatsApp popup; WhatsApp becomes the automatic fallback if the save
fails, and the "message us on WhatsApp" link stays). One record per guest link, so
updated replies overwrite instead of duplicating. The free (Spark) tier is far more
than a wedding needs.

Setup (~5 minutes):
1. Go to <https://console.firebase.google.com> → **Add project** (Analytics not needed).
2. **Build → Firestore Database → Create database** → production mode → pick a
   nearby location (e.g. `asia-south1`).
3. In the **Rules** tab paste and publish:
   ```
   rules_version = '2';
   service cloud.firestore {
     match /databases/{database}/documents {
       match /rsvps/{guest} {
         allow create, update: if true;
         allow read, delete: if false;
       }
     }
   }
   ```
   `read: if false` keeps replies private — view them in the Firebase console
   (Firestore → Data), or set `allow read: if true;` to use the **Replies**
   dashboard in `admin.html` (trade-off: anyone who guesses the URL format could
   then read the guest list — usually fine for a wedding, your call).
4. Project settings (gear icon) → **General → Your apps → Web app (</>)** →
   register an app (no hosting needed) → copy `projectId` and `apiKey` from the
   shown config.
5. Paste both into `CONFIG.firebase` in `index.html`, and into the Replies panel
   in `admin.html` when viewing. Redeploy.

The **Replies** section of `admin.html` then shows every reply plus per-event
headcounts (ladies/gents totals — your thaal count) and a CSV download.

### Alternative: log RSVPs to a Google Sheet
1. Create a Google Sheet → Extensions → Apps Script, paste:
   ```js
   function doPost(e){
     var d = JSON.parse(e.postData.contents);
     SpreadsheetApp.getActiveSpreadsheet().getActiveSheet()
       .appendRow([new Date(), d.guest, JSON.stringify(d.replies), d.note||""]);
     return ContentService.createTextOutput("ok");
   }
   ```
2. Deploy → New deployment → Web app → *Execute as: me*, *Access: anyone* → copy the URL.
3. Paste that URL into `CONFIG.sheetEndpoint` in `index.html` and redeploy.

## Preview locally

```bash
cd naeem-zahra-wedding
python3 -m http.server 8742
# open http://localhost:8742
```
