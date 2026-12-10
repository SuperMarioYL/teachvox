# TeachVox v0.1.0 — m1 demo (style pack only).
#
# Recorded from the repository root with `teachvox` already installed:
#   pip install -e .
#   vhs assets/demo.tape          # writes assets/demo.gif
#
# Output resolves relative to the working directory, so run it from the repo root.
Output assets/demo.gif

Set Shell "bash"
Set FontSize 15
Set Width 1100
Set Height 780
Set Padding 16
Set MarginFill "#0f1117"
Set Margin 8
Set Theme { "background": "#0f1117", "foreground": "#e8e8ee", "cursor": "#8b7cf6", "black": "#0f1117", "red": "#f07178", "green": "#7fd1a0", "yellow": "#e8c07d", "blue": "#82aaff", "purple": "#8b7cf6", "cyan": "#7fd1ce", "white": "#e8e8ee" }
Set TypingSpeed 35ms

Hide
Type "clear"
Enter
Show

Sleep 700ms
Type "teachvox --version"
Enter
Sleep 900ms

Type "teachvox style init --from fixtures/ --out style/"
Enter
Sleep 4s

Type "head -22 style/stylecard.md"
Enter
Sleep 4s

Type "teachvox compose fixtures/student_records.csv --style style/ --out out/"
Enter
Sleep 3s
