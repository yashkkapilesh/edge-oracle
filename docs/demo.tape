# Record the README demo GIF with vhs (https://github.com/charmbracelet/vhs):
#   vhs docs/demo.tape
Output docs/demo.gif
Set FontSize 16
Set Width 1200
Set Height 720
Set Theme "Catppuccin Mocha"

Type "pip install edge-oracle"
Enter
Sleep 2s
Type "edge-oracle --demo --max 10 --min-risk high"
Enter
Sleep 4s
Type "edge-oracle examples/stories/checkout-coupon.md --code examples/code --format gherkin --max 3 -q"
Enter
Sleep 4s
Type "edge-oracle --demo --out edge-report -q && ls edge-report"
Enter
Sleep 3s
