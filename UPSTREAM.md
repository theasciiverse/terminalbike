# For upstream

What could go back to [j-un/terminalbike](https://github.com/j-un/terminalbike).
Nothing has been sent; David decides.

1. `drawString` places each letter by its byte position, so `↑`, `↓` and `»` leave
   gaps: range over `[]rune(str)`.
2. The opening screen says `↑↓/wk/jk : Lane`; the keys are w and s, k and j.
3. At 80 columns the last 6 of the TEMP gauge's 20 cells are cut off, which are
   the first to turn red, and OVERHEAT! is outside the window.
4. Best times kept on disk, and the session log, if wanted.
