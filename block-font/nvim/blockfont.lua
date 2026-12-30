-- Block Code combos for Neovim 0.10+. Put this file in ~/.config/nvim/plugin/ and set your terminal font to "Block Code".
-- th, sh, ee, <= ... are shown as one symbol in one cell and split apart under the cursor. The file itself never changes.
-- Stray spaces at line ends and tabs are marked too; set vim.g.blockfont_spaces = false to keep your own listchars.
-- Works with the Block Code and Dense Code fonts. :BlockToggle turns it on and off. Set vim.g.blockfont_ops = false to leave operators to the terminal's own ligatures.
local api, fn = vim.api, vim.fn
local ns = api.nvim_create_namespace('blockfont')
local M = { on = true }
local ORDER = { 'th', 'sh', 'ch', 'ph', 'ng', 'ck', 'ee', 'ea', 'ai', 'ay', 'au', 'oo', 'oi', 'oa', 'ow', 'ou' }
local OPS = { ['<='] = '≤', ['>='] = '≥', ['!='] = '≠', ['->'] = '→', ['=>'] = '⇒' }
local CONS, VOWEL = {}, {}
for i, k in ipairs(ORDER) do (i <= 6 and CONS or VOWEL)[k] = 0xE400 + i - 1 end

-- Combined symbols in a line: list of { byte column (from 0), character }. Same rules as the font.
function M.scan(line)
  local low, taken, out = line:lower(), {}, {}
  local function pair(i, tbl)
    local cp, a, b = tbl[low:sub(i, i + 1)], line:sub(i, i), line:sub(i + 1, i + 1)
    if not cp or taken[i] or taken[i + 1] then return end
    if a:match('%u') then return cp + 0x40 elseif b:match('%l') then return cp end
  end
  for i = 1, #line - 1 do
    local cp = pair(i, CONS)
    if cp then
      taken[i], taken[i + 1] = low:sub(i, i + 1), true
      -- change, longed: n and g stay separate
      if not (taken[i] == 'ng' and low:find('^e[sd]?%f[^%a]', i + 2)) then out[#out + 1] = { i - 1, fn.nr2char(cp) } end
    end
  end
  for i = 1, #line - 1 do
    local cp = pair(i, VOWEL)
    if cp and not (low:sub(i, i + 1) == 'oi' and taken[i + 2] == 'ng') then   -- do|ing
      taken[i], taken[i + 1] = true, true
      out[#out + 1] = { i - 1, fn.nr2char(cp) }
    end
  end
  if vim.g.blockfont_ops ~= false then
    for i = 1, #line - 1 do
      local op = OPS[line:sub(i, i + 1)]
      if op and not line:sub(i - 1, i - 1):match('[<>=!%-]') and not line:sub(i + 2, i + 2):match('[<>=!%-]') then
        out[#out + 1] = { i - 1, op }
      end
    end
  end
  return out
end

-- Syntax colour at a position, so a symbol inside a keyword keeps the keyword's colour.
local function colour(buf, row, col)
  if vim.treesitter.highlighter.active[buf] then
    local caps = vim.treesitter.get_captures_at_pos(buf, row, col)
    for i = #caps, 1, -1 do
      local c = caps[i].capture
      if not (c:find('^_') or c == 'spell' or c == 'nospell' or c == 'conceal') then return '@' .. c .. '.' .. caps[i].lang end
    end
    return nil
  end
  local id = fn.synIDtrans(fn.synID(row + 1, col + 1, 1))
  return id ~= 0 and fn.synIDattr(id, 'name') or nil
end

local split = {}   -- per buffer: the symbol currently split open under the cursor
local function put(buf, row, col, char)
  api.nvim_buf_set_extmark(buf, ns, row, col, { end_col = col + 2, conceal = char, hl_group = colour(buf, row, col), priority = 90, undo_restore = false })
end

local function active(buf) return M.on and vim.bo[buf].buftype == '' end

local function open_under_cursor()
  local buf = api.nvim_get_current_buf()
  if not active(buf) then return end
  local s = split[buf]
  if s then split[buf] = nil; if s.tick == api.nvim_buf_get_changedtick(buf) then put(buf, s.row, s.col, s.char) end end
  local pos = api.nvim_win_get_cursor(0); local row, col = pos[1] - 1, pos[2]
  for _, m in ipairs(api.nvim_buf_get_extmarks(buf, ns, { row, math.max(col - 1, 0) }, { row, col }, { details = true })) do
    if m[3] <= col and col < m[4].end_col then
      split[buf] = { row = row, col = m[3], char = m[4].conceal, tick = api.nvim_buf_get_changedtick(buf) }
      api.nvim_buf_del_extmark(buf, ns, m[1])
    end
  end
end

local function draw()
  local buf = api.nvim_get_current_buf()
  if not active(buf) then return end
  local top, bot = fn.line('w0') - 1, fn.line('w$') + 5
  api.nvim_buf_clear_namespace(buf, ns, top, bot); split[buf] = nil
  for i, line in ipairs(api.nvim_buf_get_lines(buf, top, bot, false)) do
    for _, t in ipairs(M.scan(line)) do put(buf, top + i - 1, t[1], t[2]) end
  end
  open_under_cursor()
end

local function setup_window()
  if not active(api.nvim_get_current_buf()) then return end
  vim.wo.conceallevel, vim.wo.concealcursor = 2, 'nc'   -- normal mode splits one symbol; insert mode splits the whole line
  if vim.g.blockfont_spaces ~= false then vim.wo.list = true; vim.opt_local.listchars = { tab = '→ ', trail = '␣', nbsp = '␣' } end
  draw()
end

local group = api.nvim_create_augroup('blockfont', {})
local function plain_conceal() api.nvim_set_hl(0, 'Conceal', {}) end
plain_conceal()
api.nvim_create_autocmd('ColorScheme', { group = group, callback = plain_conceal })
api.nvim_create_autocmd({ 'BufWinEnter', 'WinEnter', 'VimEnter', 'FileType' }, { group = group, callback = vim.schedule_wrap(setup_window) })
api.nvim_create_autocmd({ 'WinScrolled', 'TextChanged', 'TextChangedI' }, { group = group, callback = draw })
api.nvim_create_autocmd('CursorMoved', { group = group, callback = open_under_cursor })
api.nvim_create_user_command('BlockToggle', function()
  M.on = not M.on
  if M.on then return setup_window() end
  for _, buf in ipairs(api.nvim_list_bufs()) do api.nvim_buf_clear_namespace(buf, ns, 0, -1) end
  split = {}
end, {})
_G.BlockFont = M
return M
