# Upcoming planned features

What we'd like Image BBS 128 to do next. Apart from the cleanup that's marked
as done, none of it is in the BBS you have now, and it may change before it gets
there.

## Knowing when a real 128 calls

A Commodore 128 has screen tricks of its own. Press `Esc`, then a letter, and
it can insert a line, delete one, clear the rest of the screen or scroll it
either way, all by itself. The BBS uses some of them on your own screen
already, and they work over the modem too, if the caller has a 128 in 128 mode
and a terminal program that lets them through. Any other terminal would show
stray letters, so the BBS has to be sure first.

- **`AT` will check what your caller's terminal can do.** After they pick
  Commodore C/G, it will show a few of these tricks and ask whether the
  screen came out right. An ANSI caller will get a test page of their own,
  with colors and cursor moves.
- **The answer will be kept with their account,** as a "real 128 connected"
  setting, so they're asked once, and can turn it on or off later.
  Setting the Computer Type to Commodore 128 isn't enough: they may be calling
  in 64 mode.
- **The visual editor will use it.** It has no keys yet to insert or delete
  a line. On a 128 that takes two characters, where another terminal has to be
  sent the rest of the page again. Scrolling and clearing can get quicker the
  same way.

Everyone else keeps the screens they have now.

## Switching between 40 and 80 columns

The console stays in the mode the 128 was in when you booted. The plan is to
switch between the two screens while the BBS runs, without taking it down.

## An Optional Features part in setup

Today in History and the test modules are on a disk of their own, which you
copy by hand (Setting up a new system). Setup will offer to do it for you.

## More code cleanup

Image has been added to by a lot of people over the years, so the same job
was sometimes done several ways, and some code was never used at all. Clearing
that up leaves more memory for your BBS, and means a fix has to be made only
once.

Gone already:

- **Six copies of the same file picker,** in `CP`, Image Terminal, the U/D
  libraries, `UX`, `DE` and the Lt. Kernal File Utility, each a little
  different. They share one now, in `sub.sysdos`, and that saved over 1.5K.
- **A second file picker in Copier 3.0** (`i.CP 128`) that nothing ever ran.
- **Part of the SIG editor** (`i/SM.sigedit`): a message base editor that was
  never finished, and saved its settings in a form nothing else could read.
  Reledit does that job.
- **`ME`,** which was `SH` under another name.
- **A version check in `CP`, Copier 3.0 and the network file module**
  (`i/SM.netfile`) that always gave the same answer, so half of it never ran.
- **Mail file names in two lengths:** some modules kept 13 characters of the
  handle and some 14, so long-named callers could miss their mail. All keep 14.
- **RETURN or ENTER?** Prompts said one or the other, whatever the caller's
  keyboard had. They name the key on the caller's own computer now.
- **Menu keys and searches worked out the long way,** in over 40 modules. They
  use BASIC 7.0's `instr` now.

Still to do:

- **The two modules that convert SIG files** (`i/SM.consig1` and
  `i/SM.consig2`) can be one.
- **`i.lo.wf`,** a separate copy of a small module just for the idle screen, is
  the last of its kind. The others are gone.
- **Text laid out by hand for 40 columns** will wrap to fit the caller's screen.
- **Extra copies of what a caller types,** made to get round a problem that has
  since been fixed, can go.
- **Asking for a suspension date** is written out twice, in E-mail and in Forced
  Mail.
