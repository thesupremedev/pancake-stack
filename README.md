# Pancake Stack 🥞

Demo video: [watch it here](https://drive.google.com/file/d/1-HYL8wWlBlO77UVNhc5L6Fwc8RyQF0xU/view?usp=sharing)

Pancake Stack is a small simulator I made to show how stacks, queues and
priority queues work. You serve a line of customers by stacking pancakes on a plate.

## What it does

The customers waiting in line are a queue. Whoever is at the front gets served first,
and new customers join at the back, so it's first in, first out.

The plate is a stack. Every pancake you click goes on top and Undo can only take off
the top one, so it's last in, first out.

The tricky part is the order ticket. You read it from top to bottom but the first
pancake you add ends up at the bottom of the plate, so you have to build every order
from the bottom up.

Sometimes a 👑 VIP shows up. VIPs don't join at the back: they go ahead of every regular
customer, but behind any VIP who was already waiting. That turns the line into a
priority queue and you can see it in the Python line under the plate
(`line.insert(0, Bear)` instead of `line.append(Bear)`).

You're also racing the clock. You get 10 seconds for the first order and every correct
serve takes a second off the next one, down to 2 seconds. If the clock runs out, the
game is over.

## Features

- Clicking a flavour pushes a pancake onto the plate (it drops in with a small animation).
- Undo pops the top pancake.
- Serve compares the plate with the ticket of the customer at the front. If it matches,
  that customer leaves and a new one joins the line. If it doesn't, a message tells you
  what went wrong and you can undo and try again.
- About 1 in 4 new customers is a VIP who skips ahead of the regulars (a priority queue).
- A countdown bar above the line. It starts at 10 seconds per order and drops by 1 second
  after each correct serve, down to 2. It turns red for the last 3 seconds and when it
  hits 0 it's game over. A wrong serve doesn't reset the clock.
- Under the plate, the app shows the last operation as Python code, like
  `plate.append("Plain")`, `plate.pop()`, `line.popleft()` or `line.insert(0, Fox)`.
- It counts how many customers you served and how many mistakes you made. Restart
  resets everything.
  
## Installation

You need Python 3.10 or newer.

```bash
git clone https://github.com/thesupremedev/pancake-stack.git
cd pancake-stack
pip install -r requirements.txt
```

## How to run

```bash
python app.py
```

Then open http://127.0.0.1:7860 in your browser. The pixel font loads from Google Fonts;
without internet the app still works with a normal font.

## How to use

1. Look at the customer at the front of the line and read their ticket from top to bottom.
2. Click the pancakes starting with the bottom one on the ticket.
3. If you click the wrong one, press Undo to take the top pancake off.
4. Press Serve. If your stack matches the ticket, the next customer moves up.
5. Watch for 👑 VIPs cutting the line.
6. Keep an eye on the clock. Each order has to be served before it runs out, and you get
   less time as you go. Press Restart after a game over.

## Project files

The rules and the interface are kept in separate files, so the game logic can be tested
without opening the GUI.

| File | What it does |
|---|---|
| `app.py` | The Gradio interface. It draws the line, the plate and the countdown bar as HTML, holds the theme, connects the buttons, and uses `gr.Timer` to tick the clock every second. |
| `game.py` | The rules, with no GUI code: the queue (`deque`), the stack (`list`), VIP insertion and the countdown. |
| `test_game.py` | 16 tests (unit, boundary and negative) |
| `requirements.txt` | The only package you need, `gradio` |

## Python concepts used

| Concept | Where |
|---|---|
| Stack | The plate is a list. `append()` pushes and `pop()` removes the top. |
| Queue | The line is a `collections.deque`. `append()` adds to the back and `popleft()` serves the front. |
| Priority queue | A VIP is placed with `insert()` after the last VIP, so VIPs come before regulars but keep their own arrival order. |
| Functions | `add_pancake()`, `undo()`, `serve()`, `add_customer()`, `tick()` |
| Conditionals | Checking the order, an empty or full plate, VIPs, running out of time |
| Loops | Drawing the customers and pancakes, finding the VIP spot, creating the first customers |
| Slicing | `plate[::-1]` flips the stack so it can be compared with the ticket |
| Dictionaries and lists | The simulator state and each customer |
| Randomness with a seed | `random.Random(seed)` makes the tests repeatable |
| Testing | `assert` tests in `test_game.py` |

## Testing

```bash
python test_game.py
```

(or `python -m pytest` if you have pytest installed)

If everything works it prints `All 16 tests passed!`. The tests check that the plate
acts like a stack and the line acts like a queue, that a correct order gets served and a
wrong one doesn't, and that the plate stops at 5 pancakes. One test serves 20 customers
in a row and checks that the time limit stops at 2 seconds. Another checks that a VIP goes
ahead of regulars but behind earlier VIPs. The timer tests check that running out of time
ends the game, that a correct serve lowers the limit and restarts the clock, and that a
wrong serve doesn't reset it. Others make sure that undoing on an empty plate, serving an
empty plate or using a flavour that doesn't exist doesn't crash anything.

## Lessons learned

The stack idea really clicked for me when I wrote the check for a correct order. The
whole thing is one line, `plate[::-1] == order`. The plate is stored bottom to top and
the ticket is read top to bottom, so one of them has to be flipped before you can
compare them. That's also exactly why the player has to build the order backwards.

I used a `deque` for the line because `popleft()` is fast, while `list.pop(0)` has to
shift every item over. The VIPs taught me that a priority queue is still a queue, it
just has a rule about where new people go in. Always inserting a VIP at position 0
would let a new VIP push in front of one who was already waiting, so I wrote a small
loop that finds the spot right after the last VIP.

Adding VIPs broke one of my own tests. The "line is a queue" test assumed the next
customer always joins at the back, and now a VIP could jump ahead. I added a `vips`
option to `new_game()` so I can test the normal queue and the VIP rule separately. I
did something similar for the timer. `game.py` has a `tick()` function that takes off
one second, and the GUI calls it every second with `gr.Timer`. In the tests I just call
`tick()` ten times instead of actually waiting ten seconds.

At one point I had a lot more in the game: levels, points, streaks, a hint button and a
history of the last six moves. I took all of it out again. It was too much for what's
meant to be a simple project, and none of it taught anything about stacks or queues.
The VIP stayed because it does, and I added the timer after that.

Gradio had some surprises too. It picks light or dark colours based on your system
setting, so my dark panels ended up next to light buttons, and I had to set every theme
colour to the same value for both modes. I also put the clock in its own `gr.HTML` box,
because redrawing the whole scene every second would have restarted the animations on
the customer cards. The timer even changed how I recorded my demo: 10 seconds isn't
enough time to explain a mistake out loud, so I do the clicks first and talk after.

## Opportunities

- I'd bring back levels and scoring, but done more carefully. The timer already makes
  the game harder as you go, so levels with taller orders would fit with it.
- I'm not sure the 2 second minimum is fair for a 3 pancake order. I'd like to have a
  few people play it and see where they give up, then adjust `MIN_TIME`.
- Customers further back in the line could give up and leave if they wait too long.
  That would show what happens when a queue backs up.
- A Redo button would add a second stack, the same way a browser's back and forward
  buttons work.
- Keyboard shortcuts for each flavour would make the faster levels less about mouse
  speed. I'd also like a mode that doesn't rely only on colour.
- More flavours and toppings, and some sound effects when you serve.
- I'd like to put it on Hugging Face Spaces so people can play it without installing
  Python.

## Wins

I'm happiest that you can't win without understanding why a stack reverses order. The
Python line under the plate shows what each click actually does, so you see
`plate.append("Plain")` or `line.popleft()` happen while you play.

I'm also proud of the VIP idea. It adds a third data structure without making the game
complicated. When a VIP cuts in you can see the line stop being first in, first out,
and the code changes from `line.append` to `line.insert`.

I'm glad I kept the rules in `game.py` with no GUI code. It made it easy to write 16
tests, and when I added the timer I could test it without waiting for a real clock.

## Acknowledgements

The idea comes from the stack-of-plates and coffee-line examples in the CISC-121
"Interactive Stacks and Queues" notebook by Dr. Rahatara Ferdousi. The app is built with
[Gradio](https://www.gradio.app/).
