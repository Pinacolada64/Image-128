# Upcoming planned features

What we'd like Image BBS 128 to do next. None of it is in the BBS you have
now, and it may change before it gets there.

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
