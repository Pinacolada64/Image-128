-- quotes.lua: pandoc filter for the docs' PDFs. The .adoc docs use straight
-- quotes, which Asciidoctor leaves alone and LaTeX prints as a closing quote
-- on both sides ("Idle tools" as ”Idle tools”). Text quotes become
-- typographer's quotes by where they stand: after the start of a paragraph,
-- a space or an opening bracket, and with text after it, an opening quote;
-- otherwise a closing one (and ' inside a word an apostrophe). Code
-- (`a$="x"`) isn't text: pandoc keeps it in Code and CodeBlock elements,
-- which this doesn't touch.
local opens_after = { [' '] = true, ['('] = true, ['['] = true, ['{'] = true,
                      ['\u{2014}'] = true, ['\u{2013}'] = true, ['/'] = true }

-- a quote opens after one of those, and only with text right after it: one
-- with a space, closing punctuation or the end after it closes ("Command? "
-- ends with a closing quote, and the " key in (Shift+2, ") is one too).
local closes_before = { [')'] = true, [']'] = true, [','] = true, ['.'] = true,
                        [';'] = true, [':'] = true, ['!'] = true, ['?'] = true }
-- more: whether text (bold, code...) follows this Str's last
-- character, not a space or the end
local function curl(s, prev, more)
  local out, chars = {}, {}
  for _, c in utf8.codes(s) do
    chars[#chars + 1] = utf8.char(c)
  end
  for i, ch in ipairs(chars) do
    local nxt = chars[i + 1]
    local after = (nxt ~= nil and not closes_before[nxt]) or (nxt == nil and more)
    local opens = (prev == nil or opens_after[prev]) and after
    if ch == '"' then
      ch = opens and '\u{201C}' or '\u{201D}'
    elseif ch == "'" then
      ch = opens and '\u{2018}' or '\u{2019}'
    end
    out[#out + 1] = ch
    prev = ch
  end
  return table.concat(out), prev
end

-- the last character before each inline, across Str, Space and the others;
-- nil at the start of a block (or after a line break)
local function walk(inlines, prev)
  for i, el in ipairs(inlines) do
    if el.t == 'Str' then
      local nxt = inlines[i + 1]
      local more = nxt ~= nil and nxt.t ~= 'Space' and nxt.t ~= 'SoftBreak' and nxt.t ~= 'LineBreak'
      el.text, prev = curl(el.text, prev, more)
    elseif el.t == 'Space' or el.t == 'SoftBreak' then
      prev = ' '
    elseif el.t == 'LineBreak' then
      prev = nil
    elseif el.t == 'Code' or el.t == 'Math' or el.t == 'RawInline' then
      prev = 'x'
    elseif el.content then
      -- Emph, Strong, Span, Link, Quoted...: their text, then what follows
      -- them carries on from their last character
      prev = walk(el.content, prev)
    else
      prev = 'x'
    end
  end
  return prev
end

local function block(el)
  walk(el.content, nil)
  return el
end

return {
  { Para = block, Plain = block, Header = block },
}
