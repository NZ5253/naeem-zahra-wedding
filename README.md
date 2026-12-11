# Naeem & Zahra — Wedding Invitation

A personalised digital wedding invitation (in the style of the Invitely invite you received),
built as a single static page — no framework, no build step, free to host.

## Files

| File | Purpose |
|---|---|
| `index.html` | The invitation itself. All design + logic in one file. |
| `admin.html` | The guest manager: your guest list, each guest's personal link and WhatsApp message, who has replied, and the headcount per event. **Don't share this link with guests.** |
| `assets/ring.webp` | The ruby signet-ring artwork (names digitally removed; yours overlay as live text — edit them in the `.gnames` markup/CSS). |
| `assets/paper.jpg`, `assets/corner-*.webp` | Parchment texture and corner foliage artwork. |
| `assets/music.mp3` | *(optional — add yourself)* background audio for the Music button. |
| `tests/` | Automated end-to-end test of the whole invite-and-reply flow (`python3 tests/run_e2e.py`). Not deployed. |
| `assets/KanzalMarjaan.woff2` | *(optional — add yourself)* the Kanz al-Marjaan font; the page uses it automatically if present, otherwise falls back to similar Google fonts. |

## Deploy (pick one — all free)

**Vercel (like the invite you received):**
1. Go to <https://vercel.com/new>, sign in.
2. Drag-and-drop this `naeem-zahra-wedding` folder (or push it to GitHub and import).
3. You get a URL like `https://naeem-zahra.vercel.app`.

**Netlify:** drag the folder onto <https://app.netlify.com/drop>.

**GitHub Pages:** push to a repo → Settings → Pages → deploy from branch.

## Before sharing — edit `CONFIG` at the top of the `<script>` in `index.html`

- `whatsapp`: the number that receives RSVPs — set to `4917643277891`.
- `events[*].start/end`, `time`, `whenText`: all events are set to 8:30 PM (confirmed); edit here if a time ever changes.
- `events[*].hijri`: the Hijri dates are 6, 8, 10 and 13 Shawwal al-Mukarram 1448 H (Misri calendar) — confirm with the family.
- `venue` / `mapQuery`: check the Google-Maps search text opens the right place.
- `salaamsMen` / `salaamsLadies`: family names for the salaams section.
- Arabic/Urdu spellings in the hero (`index.html`, "names" block): confirm
  نعيم / زهرة and the fathers' lines are spelled the way your family writes them.

## Inviting guests and keeping track

Everything happens in the guest manager: open `https://your-site/admin.html` (the deployed
one, always in the same browser).

**1. Add your guests.** Type a name, tap how many are invited (Sau, 1 lady, 1 gent, couple,
2 + 2, or custom) and which events, then *Add to list*. Put one name per line to add several
guests with the same numbers at once. *Custom per event* lets you untick events and set
different numbers for each. *Edit* on a row changes a guest later; if their link was already
sent it changes, so the row goes back to "not sent" and you send it again.

**2. Send the links.** Tap *WhatsApp* on a row, choose the contact, send. The row is marked
"sent". Each link carries the guest's name, their numbers per event and a short reference,
for example `https://your-site/?i=eyJuIjoi...`. Guests see only the events and dates they are
invited to.

**3. Collect the replies.** A guest taps *Send Reply* and their answer arrives one of two ways:

- **WhatsApp (works out of the box).** A filled-in message opens addressed to you; they press
  send. Copy that message and paste it into *Record a reply* in the manager. It finds the
  guest by the reference at the bottom of the message (or by name) and fills in their row.
  For a reply given by phone or in person, use *Set reply* on the row.
- **Online guest book (optional, see below).** Replies save themselves and appear on the
  right row when you open the manager. Nothing to paste.

**4. See where you stand.** The filter buttons show who is *Not sent*, *Waiting for reply*
and *Replied*. *Headcount* shows, per event, how many ladies and gents are coming and how
many households have not answered. A reply for more people or events than you invited is
flagged in red on the row.

**5. Keep a backup.** The list is saved only in that one browser. Press *Save backup* after
each session and keep the file; *Restore backup* loads it back, on the same or another
device, without creating duplicates. *Download spreadsheet (CSV)* gives the whole list with
replies for Excel.

The plain address with no `?i=` shows a general invitation to all four events and asks the
guest for their name when they reply. Those replies are listed under *Other replies* and are
included in the headcount. Only broadcast it if everyone in the group is invited to everything.

The name and numbers are written in the link itself, so a guest who edits their link can
change them. The reply is still checked against your list, which is why over-invitations are
flagged.

## Online guest book (Firebase, optional, free)

With Firebase configured, *Send Reply* saves straight into a Cloud Firestore database: no
WhatsApp popup for the guest, and WhatsApp becomes the automatic fallback if saving fails.
One record per guest, so an updated reply overwrites the old one. The free (Spark) tier is
far more than a wedding needs. Set it up **before** sending invitations, because replies sent
by WhatsApp earlier are not in the database (you can still paste those in).

**Already set up for this card:** Firebase project `naeem-zahra-wedding` (free Spark plan, database stored
in Europe, `eur3`), and its ID and web key are in `CONFIG.firebase`. The steps below are how it was done.

1. Go to <https://console.firebase.google.com> → **Add project** (Analytics not needed).
2. **Build → Firestore Database → Create database** → production mode → pick a nearby
   location (e.g. `asia-south1`).
3. **Build → Authentication → Get started → Email/Password → Enable**, then **Users → Add
   user** with an email and password of your choice. Copy that user's **User UID**.
4. In Firestore's **Rules** tab paste this, put your User UID in place of
   `PASTE-YOUR-USER-UID`, and publish:
   ```
   rules_version = '2';
   service cloud.firestore {
     match /databases/{database}/documents {
       match /rsvps/{guest} {
         // anyone with an invitation may save or update a reply of the expected shape
         allow create, update: if request.resource.data.keys().hasOnly(['guest','note','updatedAt','events'])
                               && request.resource.data.guest is string && request.resource.data.guest.size() <= 120
                               && request.resource.data.note is string && request.resource.data.note.size() <= 600
                               && request.resource.data.events is map && request.resource.data.events.size() <= 8;
         // only you can read the replies
         allow read: if request.auth != null && request.auth.uid == 'PASTE-YOUR-USER-UID';
         allow delete: if false;
       }
     }
   }
   ```
5. Project settings (gear icon) → **General → Your apps → Web app (</>)** → register an app
   (no hosting needed) → copy `projectId` and `apiKey` from the shown config.
6. Paste both into `CONFIG.firebase` in `index.html` and redeploy.
7. Open the manager. It picks up the project ID and key by itself; under *Online replies*
   enter the admin email and password from step 3 and press *Load replies*. The password is
   never saved, so you type it each time you open the manager.

Simpler but less private: skip step 3 and use `allow read: if true;`. Then no sign-in is
needed, but anyone who finds the project ID in the page source could read your guests' names
and replies.

### Alternative: also log RSVPs to a Google Sheet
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

## Testing

```bash
python3 tests/run_e2e.py
```

Needs Python 3 and Chrome or Chromium. It serves the site locally, stands in for the Firebase
guest book, and plays both roles in a headless browser: the host building the list, sending,
recording replies and restoring a backup, and guests opening their links and replying by
WhatsApp and online. Run it after any change to `index.html` or `admin.html`. If you rename
an event or change the event list, update `EVENTS` at the top of the script in `admin.html`
to match `CONFIG.events` in `index.html`.

## Preview locally

```bash
cd naeem-zahra-wedding
python3 -m http.server 8742
# open http://localhost:8742
```
