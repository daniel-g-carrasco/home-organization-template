# Folder Guides

Important folders can contain a small `00-readme.md` file: a title and three
to six bullets with the rules of that folder (what an object is there, how
files are named, where the neighbouring things go).

Do not put a guide in every small folder or inside objects. Use them where a
folder is a decision point: the `data` root, the domains, and classes with a
rule of their own (`personal/taxes` by year, `personal/events`,
`personal/call-recordings`, `media/photos`). The camera roll gets no guide, so
it holds only media named by date.

`templates/folder-readme.md` is a longer shape for hand-written guides.

Install managed guides with:

```bash
scripts/install-folder-readmes --apply
```

Update only managed guides with:

```bash
scripts/install-folder-readmes --apply --update-managed
```

The installer will not overwrite an unmanaged or locally edited file unless it
contains its management marker and `--update-managed` is provided.
