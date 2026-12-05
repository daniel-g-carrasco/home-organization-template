# Inbox Triage

Automatic filing proposals for documents that land in `~/data/inbox` (scans,
files saved from the browser, documents uploaded from a phone through a sync
client). Nothing moves without a confirmation, and nothing leaves the computer.

## How It Works

- `inbox-triage.path` (systemd user unit) watches `~/data/inbox`; on a change it
  starts `inbox-triage.service`, which waits until no file in the inbox has
  changed for 15 seconds, so whoever is writing (a sync client, the scanner, a browser) has finished.
- `scripts/inbox-triage --notify` looks at the files in the inbox root
  (`00-review/` and hidden files are ignored). For each file it extracts text with
  `pdftotext`, falls back to OCR (`pdftoppm` + `tesseract`) for scans and
  images, reads the text of `docx`/`odt`, and applies the first matching rule.
- A notification lists the proposals with two buttons: **File them** moves the
  files, **Open inbox** opens the folder. Files without a rule stay in the
  inbox. A file is notified once; it is proposed again only if it changes.
  The notification runs in its own transient unit (`inbox-triage-ask-*`),
  so files arriving while it waits for an answer are picked up too.
- Destination names get the document date in front (`2025-07-30 receipt.pdf`)
  when the date is reliable: a complete date in the name, or a date printed
  next to an "issue date" style label. A year in the name (`tax return
  2022.pdf`) is used for the year folder but adds no prefix. If the only date
  is the file's modification time, rules that need a year leave the file in
  the inbox rather than guess.
- Never overwrites: an identical file already at the destination is dropped, a
  different one gets ` (2)`. Every move is logged in
  `~/.local/state/inbox-triage/log.tsv`.

## Commands

```bash
inbox-triage            # show the proposals, move nothing
inbox-triage --apply    # move what has a proposal
```

## Rules

The script reads `policies/triage-rules.toml` when it exists and
`policies/triage-rules.example.toml` otherwise; `INBOX_TRIAGE_RULES` points it
at any other file. Start by copying the example and replacing its example
objects (`main-bank`, `family-car`, ...) with your own folders.

The first match wins, so order matters: documents that mention other things
come first (a police report lists the lost bank cards, a utility bill explains
how to pay, a phone bill quotes the bank account for direct debit). Patterns
are case-insensitive regular expressions, also matched against the text with
spaces removed, because OCR and some PDFs print `I R R E V O C A B L E`.

Dates written in words are recognised in English and Italian. The labels that
mark a reliable date ("data di emissione", "in data", ...) are Italian in the
script: add the labels of your own language to `KEYDATE`.

## Installation

```bash
# tesseract from your distribution or Homebrew, plus the language models
mkdir -p ~/.local/share/tessdata && cd ~/.local/share/tessdata
for l in eng ita osd; do curl -fsSLO https://github.com/tesseract-ocr/tessdata_fast/raw/4.1.0/$l.traineddata; done
ln -sfn ~/dev/home-organization-template/scripts/inbox-triage ~/.local/bin/inbox-triage
cp ~/dev/home-organization-template/systemd/inbox-triage.{path,service} ~/.config/systemd/user/
systemctl --user daemon-reload && systemctl --user enable --now inbox-triage.path
```

OCR uses English and Italian by default; set `INBOX_TRIAGE_OCR_LANGS` (tesseract
`-l` syntax, for example `eng+deu`) to change it, and download the matching
models; for the service, add `Environment=INBOX_TRIAGE_OCR_LANGS=eng+deu` with
`systemctl --user edit inbox-triage.service`. The notification needs
`notify-send` with action support (libnotify 0.7.9 or newer) and a
notification daemon that shows actions.

## Not Done (on purpose)

- No AI classification: the rules cover the recurring documents, and sending
  document text to an online model is a separate decision. A file without a
  rule simply waits in the inbox.
- No watch on `~/scratch/downloads`: downloads are transient by design; a
  document worth keeping is dropped into `~/data/inbox` and the triage takes
  it from there.
