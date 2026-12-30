-- Run with nvim/test.sh from block-font/
local M = dofile('nvim/blockfont.lua')
local n = 0
for line in io.lines('nvim/words.tsv') do   -- word <tab> what the reading font draws
  local word, want = line:match('^(.-)\t(.*)$'); local at, got, i = {}, {}, 1
  for _, t in ipairs(M.scan(word)) do at[t[1] + 1] = true end
  while i <= #word do local w = at[i] and 2 or 1; got[#got + 1] = word:sub(i, i + w - 1); i = i + w end
  assert(table.concat(got, ' ') == want, word .. ': ' .. table.concat(got, ' ') .. ' / ' .. want); n = n + 1
end
assert(n > 9000)
vim.o.lines, vim.o.columns = 20, 60
vim.api.nvim_buf_set_lines(0, 0, -1, false, { 'the ship', 'with open(path) as f:', 'if a <= b and a <=> b:', 'x = 1  ' })
vim.bo.filetype = 'python'; vim.cmd('syntax on'); vim.cmd('doautocmd BufWinEnter'); vim.cmd('redraw'); vim.wait(30)
local function row(r) vim.cmd('redraw'); local s = {}; for c = 1, 24 do s[#s + 1] = vim.fn.screenstring(r, c) end; return (table.concat(s):gsub('%s+$', '')) end
local ch = vim.fn.nr2char
local function go(r, c) vim.api.nvim_win_set_cursor(0, { r, c }); vim.cmd('doautocmd CursorMoved') end
go(1, 5); assert(row(1) == ch(0xE400) .. 'e ' .. 'ship', row(1))            -- cursor on sh: only sh splits
go(1, 0); assert(row(1) == 'the ' .. ch(0xE401) .. 'ip', row(1))            -- on th: only th splits
assert(row(2) == 'wi' .. ch(0xE400) .. ' open(pa' .. ch(0xE400) .. ') as f:', row(2))
assert(row(3) == 'if a ≤ b and a <=> b:', row(3))
assert(row(4) == 'x = 1␣␣', row(4))
local ns, found = vim.api.nvim_get_namespaces().blockfont, false
for _, m in ipairs(vim.api.nvim_buf_get_extmarks(0, ns, { 1, 0 }, { 1, -1 }, { details = true })) do
  if m[3] == 2 then found = m[4].hl_group end end
assert(found and found ~= 'Normal', 'keyword colour lost')
assert(vim.api.nvim_buf_get_lines(0, 0, 1, false)[1] == 'the ship')
vim.cmd('BlockToggle'); assert(row(2) == 'with open(path) as f:'); vim.cmd('BlockToggle'); assert(row(2) ~= 'with open(path) as f:')
local big = {}; for i = 1, 3000 do big[i] = ('the check should return each thing with ease and show %d'):format(i):rep(2, ' ') end
vim.api.nvim_buf_set_lines(0, 0, -1, false, big); vim.o.lines = 60
local t = vim.uv.hrtime(); for _ = 1, 20 do vim.cmd('doautocmd WinScrolled') end
local ms = (vim.uv.hrtime() - t) / 20e6; assert(ms < 50, 'slow: ' .. ms)
print(('ok: %d words match the font; %.1f ms to redraw a dense 60-line screen; keyword colour %s'):format(n, ms, found)); vim.cmd('qa!')
