#!/bin/sh
# Usage: sh nvim/test.sh [path to nvim]. Fails at the first wrong result.
python3 nvim/words.py && timeout 20 "${1:-nvim}" --clean --headless -c 'lua local ok, e = xpcall(dofile, debug.traceback, "nvim/test.lua"); if not ok then io.stderr:write(e .. "\n"); vim.cmd("cquit 1") end' -c 'qa!'
