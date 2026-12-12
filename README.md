# Dino Swamp Hop

A dice-and-math race for one to four players who take turns. Each player's dinosaur hops along 40 numbered stepping stones across the swamp to the nest. Roll the dice, work out the answer, and hop that many stones. The first dinosaur to reach the nest wins.

It is an original game in the spirit of the classic roll-and-add board games, with its own swamp path, dinosaurs, art and sounds.

**Players.** On the setup screen choose 1 to 4 players. Tap a player's dinosaur, name or level to change it (green T. rex, orange Triceratops, purple Stegosaurus, blue Long-neck).

**Levels, set for each player:**
- **Little (ages 4 to 6):** two dice with 1 to 3 dots, always add. Answer buttons show dots too. A wrong answer numbers every dot on the dice so they can count along.
- **Kid (ages 6 to 8):** two regular dice, add or take away, with "count on" and "count back" hints.
- **Big Kid (ages 8 and up, and grown-ups):** three dice, add the first two and take away the third.

**Special stones:**
- **Log bridge (brown):** zoom ahead up the log.
- **Sleepy gator (mossy green):** slide back down the mud slide.
- **Firefly pad (glowing yellow):** odd or even? The dots are shown in pairs, so every dot with a buddy means even. Right answer: even hops 2, odd hops 1.
- **Dragonfly pad (light blue):** a bonus question for your level (counting, bigger number, what comes next; adding, take away, 10 more; times tables, two-digit adding, halves). Right answer hops 1.

Wrong answers never cost anything: you just try again with a hint. Each answer right on the first try earns a star, shown at the end. Every turn, question and hop is read aloud (Voice button), and the dinosaur counts the stone numbers as it hops.

**Playing.** Tap the board, tap ROLL, or press the space bar to roll. Tap an answer, or press 1, 2 or 3.

**Sound.** A bouncy swamp tune and cartoon sound effects, all original and made in the browser (no sound files). The Music and Sound buttons turn them off.

Single-file HTML5 game: open `index.html`. Installs on Android from Chrome (Install app) and then works with no internet.

## Tests
`python3 tests/run.py` checks the path and special stones, checks thousands of generated questions at every level, tests a turn with a wrong then right answer, each special stone, and the finish, plays 40 full games with 1 to 4 players and random answers, and tries real clicks. Add a folder to save screenshots: `python3 tests/run.py "" shots`.

When you change a file, bump `CACHE` in `sw.js` so phones pick up the new version.
