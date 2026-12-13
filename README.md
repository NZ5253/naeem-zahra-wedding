# Naeem & Zahra — Wedding Invitation

A personalised digital wedding invitation: plain files, no framework, no build step, free to host.

The card opens from a ruby set in carved marble, the *ajab yaqoot ahmar* of the family's text. Touch
it and you fall through the stone; an eight-pointed star opens and the card writes itself. The words
are the family's own handwritten pages. In every event's pomegranate, one ruby seed is lit for each
seat kept for that guest, and a topi is crocheted a few stitches further every day until the first
event.

## Files

| File | Purpose |
|---|---|
| `index.html` | The invitation: text, design and settings. This is the file to edit. |
| `admin.html` | The guest manager: your guest list, each guest's personal link and WhatsApp message, who has replied, and the headcount per event. **Don't share this link with guests.** |
| `assets/ruby.js`, `garden.js`, `art.js` | The ruby, the pen drawings and the topi. Nothing to edit here. |
| `assets/*.webp` | The carved marble, the stitched ribbon, the paper, and a still picture of the ruby for phones that cannot draw it live. |
| `assets/og.jpg` | The picture WhatsApp shows next to a link. |
| `assets/music.mp3` | *(optional, add yourself)* background audio; a music button then appears. |
| `assets/KanzalMarjaan.woff2` | *(optional, add yourself)* the Kanz al-Marjaan font. Remove the two comment marks at the top of the styles in `index.html` and all Lisan al-Dawat text uses it. |
| `tests/` | Automated test of the whole invite-and-reply flow (`python3 tests/run_e2e.py`). Not deployed. |
| `design/` | The scripts that made the artwork. Not needed for the site, not deployed. |

## Deploy (pick one — all free)

**Vercel (this card is there, and updates itself on every push to GitHub):**
1. Go to <https://vercel.com/new>, sign in.
2. Push this folder to GitHub and import it.
3. You get a URL like `https://naeem-zahra-wedding.vercel.app`.

**Netlify:** drag the folder onto <https://app.netlify.com/drop>.

**GitHub Pages:** push to a repo → Settings → Pages → deploy from branch.

## Changing the card: `CONFIG` in `index.html`

- `events`: the three events. `title` and `lines` are the Lisan al-Dawat text, where `[letters in
  brackets]` are set small and raised. `time`, `whenText`, `start` and `end` must be changed together.
  `venue` is shown in English and `mapQuery` is what the *Map* link searches for.
- `active:false` switches an event off. *Reet ni Majlis* (13 March) is switched off because it is not
  on the family's pages. Don't delete it or change the order: the guest links count on it.
- `ladiesOnly:true` (the Majlis) means gents are neither invited nor counted.
- `phone`: the number on the card for guests who cannot come. `whatsapp`: the number that receives replies.
- `salaamsMen` / `salaamsLadies`: the names in the salaams.
- `topiFrom`: the day the topi was begun.

The opening text (bismillah to *Libas al-Anwar*) and its English translation are in `index.html`
under "PAGE ONE". The two large names are drawings: see `design/README.md` to change them.

If you switch an event on or off, or change who it is for, do the same in `EVENTS` at the top of the
script in `admin.html`.

Handy links: add `#rsvp` to a guest's link to go straight to the reply form, or `?noanim` (`&noanim`
on a personal link) to skip the ruby. Search engines are asked not to list the page.

## Inviting guests and keeping track

Everything happens in the guest manager: open `https://your-site/admin.html` (the deployed
one, always in the same browser).

**1. Add your guests.** Type a name, tap how many are invited (Sau, 1 lady, 1 gent, couple,
2 + 2, or custom) and which events, then *Add to list*. The Majlis takes the ladies' number only. Put one name per line to add several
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

The plain address with no `?i=` shows a general invitation to all three events and asks the
guest for their name when they reply. Those replies are listed under *Other replies* and are
included in the headcount. Only broadcast it if everyone in the group is invited to everything.

The name and numbers are written in the link itself, so a guest who edits their link can
change them. The reply is still checked against your list, which is why over-invitations are
flagged.

## A printed card

Open a guest's link on a computer and print it (Ctrl+P, then a printer or *Save as PDF*): four A4
pages with that guest's name and numbers filled in: the ruby as the cover, the names, the events
and the salaams. Turn on *Background graphics* in the print window. Printed from a phone, the cover is left out.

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
WhatsApp and online. Run it after any change to `index.html` or `admin.html`.

## Preview locally

```bash
python3 -m http.server 8742
# open http://localhost:8742
```

Opening `index.html` by double-click works too, but then the ruby is a still picture: browsers
only draw it live from a web address.

In a preview *Send Reply* shows what a guest would see but sends nothing, so it can be tried
freely. The guest manager warns that links made there do not open for guests: the real list lives
in the manager on the site.
