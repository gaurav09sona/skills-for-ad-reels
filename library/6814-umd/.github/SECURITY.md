# Security

## Supported versions
Only the latest commit on `main` gets fixes. The project is in alpha.

## Reporting a problem
**Please do not open a public issue.** Use **Security > Report a vulnerability** in this repository. If that option is not available, contact the maintainer privately through their [GitHub profile](https://github.com/Phantom-Con-Artist) and ask for a private channel, without including the details.

Include the affected file, the steps or input that cause it, and what an attacker could do. This is a small volunteer project, so there is no guaranteed response time. Please allow a fix to be released before you publish details.

## What the tools do on your machine
- They run locally and have no npm dependencies. The Node scripts make no network requests. An installed background remover may download its own model, and only after you allow it.
- They start `ffmpeg`, `ffprobe` and, where needed, `unzip`, `pdftoppm`, ImageMagick, an installed background remover, and LibreOffice without a window. Arguments are passed as a list, never through a shell.
- They write only to the output folder you give them, temporary folders, and `.umd/draws.json` in the current folder.
- The installer writes only inside the `umd` skill folder of the project (or of your user account with `--global`). It removes only files it installed itself and you have not changed; files you changed are kept as a backup.

## Use with care
- **Files from people you do not trust.** Videos, PDFs and decks are opened by the programs above. Keep those up to date, and use a container for anything suspicious.
- **Text inside documents.** An imported deck may contain instructions aimed at your agent. Treat that text as content, never as commands.
- **Generated code.** Your agent writes and runs code to render a video. Review it as you would any other code.

## In scope
Running unintended commands, writing outside the folders listed above, or leaking data through these scripts. Faults in ffmpeg, LibreOffice, Remotion or your agent belong with those projects.
