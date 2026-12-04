# Lyntjies

'n Eenvoudige oefenprogram vir kleuters om letters, getalle en prentjies na te trek op 'n iPad of foon. A toddler tracing app (Afrikaans) for letters, numbers and simple pictures.

- Everything runs in the browser. Drawings are scored on the device and nothing is uploaded.
- Grown-up settings: hold the gear on the home screen for 1.5 seconds. Moeilikheid (Maklik / Normaal / Moeilik) picks both the content and how strict the stars are (Maklik scores out of 3 stars, Normaal and Moeilik out of 5):
  - Maklik: simple letters (C H I L O S T U V X), numbers 0 to 5, basic shapes (circle, square, triangle, cross, wave, heart), lenient scoring.
  - Normaal: full alphabet, 0 to 10, everyday pictures.
  - Moeilik: adds short Afrikaans words, numbers to 20 plus 25, 50 and 100, and detailed pictures (butterfly, rocket, snail and more), stricter scoring.
- Herhaal-skryf (repeat writing, under the gear): three handwriting rows with one faint example at the start of the first row. The child writes it as many times as fits and taps the tick; each attempt gets a green, yellow or red dot and the stars are the average (fewer than 3 attempts lowers the score). Auto-check is off in this mode.
- Confetti only for full stars. Streak: full stars 10 times in a row (across items, kept between launches) shows bigger confetti and fireworks and plays a clip from `audio/streak/` in the group chosen under *Reeks-musiek* (Geen, Vivaldi, Bach, Rock or Pop); ten small dots on the score card show progress, and anything less than full stars resets it.
- Optional recorded audio clips: see [audio/LEESMY.md](audio/LEESMY.md).
- Works offline after the first visit: the page, fonts and clips are stored on the device by `sw.js` and served from there, so a bad network doesn't slow it down. Updates download in the background and show from the next launch.

## iPad
Open the GitHub Pages link in Safari, tap Share, then **Add to Home Screen**. It opens full screen like an app.

## Editing
The whole app is `index.html`. Change it and push to `main`; GitHub Pages updates in a minute or two. Updates reach iPads on the next launch after they've downloaded in the background.
