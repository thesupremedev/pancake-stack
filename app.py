# Pancake Stack GUI

import gradio as gr

import game


# drawing
def pancake(flavor, small=False, new=False):
    size = "small" if small else "big"
    drop = " drop" if new else ""

    return (f'<div class="pancake {size}{drop}" style="background:{game.FLAVORS[flavor]}">'
            f'{game.EMOJI[flavor]}</div>')


def customer_card(customer, label):
    ticket = "".join(pancake(f, small=True) for f in customer["order"])
    tag = f'<div class="tag">{label}</div>' if label else '<div class="tag blank">.</div>'
    css = "card front" if label == "FRONT" else "card"

    if customer["vip"]:
        css += " vip"
        tag += '<div class="vipbadge">👑 VIP</div>'
    else:
        tag += '<div class="vipbadge blank">.</div>'

    return (f'<div class="{css}">{tag}<div class="face">{customer["emoji"]}</div>'
            f'<div class="name">{customer["name"]}</div>'
            f'<div class="ticket">{ticket}</div></div>')


# Turn the game state into HTML
def draw(state, just_added=False):
    # the queue: front on the left
    cards = []
    count = len(state["line"])

    for i, customer in enumerate(state["line"]):
        label = "FRONT" if i == 0 else ("BACK" if i == count - 1 else "")
        cards.append(customer_card(customer, label))

    # the stack: drawn top first so reverse the list
    cakes = []

    for i, flavor in enumerate(reversed(state["plate"])):
        cakes.append(pancake(flavor, new=(i == 0 and just_added)))
    if not cakes:
        cakes.append('<div class="empty">empty plate</div>')

    code = f'<div class="code">{state["last_code"]}</div>' if state["last_code"] else ""

    over = " over" if state["game_over"] else ""

    return f"""
    <div class="sim{over}">
      <div class="scene">
        <div class="panel">
          <div class="title">Customer line <span>queue: first in, first out</span></div>
          <div class="cards">{"".join(cards)}</div>
          <div class="hint">
            Tickets are read from top to bottom. 👑 VIPs skip ahead of regular customers.
          </div>
        </div>
        <div class="panel plate">
          <div class="title">Your plate <span>stack: last in, first out</span></div>
          <div class="stack">{"".join(cakes)}</div>
          <div class="dish"></div>
          {code}
        </div>
      </div>
      <div class="msg {state["result"]}">{state["message"]}</div>
      <div class="score">
        <div class="ok">SERVED {state["served"]}</div>
        <div class="ko">MISSES {state["mistakes"]}</div>
      </div>
    </div>
    """


# The countdown bar. It drains smoothly to where it will be after the next tick.
def draw_clock(state):
    limit = state["time_limit"]
    left = state["time_left"]

    if state["game_over"]:
        return '<div class="clock low"><span>GAME OVER</span></div>'

    start_width = left / limit * 100
    end_width = (left - 1) / limit * 100
    low = " low" if left <= 3 else ""

    return (f'<div class="clock{low}">'
            f'<div class="bar" style="--from: {start_width}%; --to: {end_width}%"></div>'
            f'<span>⏱ {left}s</span></div>')


# button handlers

def start():
    state = game.new_game()

    return state, draw(state), draw_clock(state)


def on_add(flavor):
    def handler(state):
        game.add_pancake(state, flavor)
        return state, draw(state, just_added=True)

    return handler


def on_undo(state):
    game.undo(state)

    return state, draw(state)


def on_serve(state):
    game.serve(state)

    return state, draw(state), draw_clock(state)


# Runs every second. The scene only needs redrawing when time runs out.
def on_tick(state):
    if state is None or state["game_over"]:
        return state, gr.skip(), gr.skip()

    game.tick(state)
    scene = draw(state) if state["game_over"] else gr.skip()

    return state, scene, draw_clock(state)


# layout
CSS = """
/* the app's theme: deep navy, amber neon, cyan for code */
.gradio-container {
    max-width: 960px !important;
    margin: auto;
}

h1 {
    font-family: 'Press Start 2P', monospace !important;
    font-size: 1.5em !important;
    color: #ffb020 !important;
    text-shadow: 0 0 12px rgba(255,176,32,0.55);
    letter-spacing: 1px;
}

/* fixed width so the page doesn't jump around when the message changes */
.sim {
    width: min(900px, calc(100vw - 40px));
    margin: 0 auto;
}

.scene {
    display: grid;
    grid-template-columns: 1.6fr 1fr;
    gap: 14px;
}

.panel {
    background: #151a2e;
    border: 2px solid #2b3358;
    border-radius: 12px;
    padding: 12px;
    color: #e6e9f5;
    box-shadow: inset 0 0 24px rgba(0,0,0,0.35);
}

.title {
    font-weight: 700;
    font-size: 1.05em;
    margin-bottom: 10px;
    color: #ffffff;
}

.title span {
    font-weight: 400;
    font-size: 0.8em;
    color: #4de1ff;
    margin-left: 6px;
}

.cards {
    display: flex;
    gap: 10px;
}

.card {
    flex: 1;
    background: #1c2240;
    border: 2px solid #2b3358;
    border-radius: 10px;
    padding: 8px 4px;
    text-align: center;
}

.card.front {
    border-color: #ffb020;
    box-shadow: 0 0 14px rgba(255,176,32,0.45);
    animation: pulse 1.6s ease-in-out infinite;
}

@keyframes pulse {
    50% {
        box-shadow: 0 0 22px rgba(255,176,32,0.75);
    }
}

.tag {
    font-family: 'Press Start 2P', monospace;
    font-size: 0.5em;
    color: #ffb020;
    margin-bottom: 4px;
}

.tag.blank, .vipbadge.blank {
    visibility: hidden;
}

.card.vip {
    background: linear-gradient(180deg, #2a1f48, #1c2240);
    border-color: #c77dff;
}

.card.vip.front {
    border-color: #ffb020;
}

.vipbadge {
    font-size: 0.7em;
    font-weight: 700;
    color: #e0aaff;
}

.face {
    font-size: 2.2em;
}

.name {
    font-weight: 600;
    margin-bottom: 6px;
    color: #e6e9f5;
}

.ticket {
    border: 1px dashed #3d4778;
    border-radius: 8px;
    padding: 4px;
    margin: 0 6px;
    background: #12162a;
}

.hint {
    font-size: 0.8em;
    color: #8a93b8;
    margin-top: 8px;
}

.pancake {
    margin: 2px auto;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: inset 0 -4px 0 rgba(0,0,0,0.25);
}

.pancake.big {
    width: 140px;
    height: 30px;
}

.pancake.small {
    width: 60px;
    height: 15px;
    font-size: 0.6em;
}

.pancake.drop {
    animation: drop 0.3s ease-out;
}

@keyframes drop {
    from {
        transform: translateY(-40px);
        opacity: 0.3;
    }
}

.plate {
    text-align: center;
}

.stack {
    min-height: 180px;
    display: flex;
    flex-direction: column;
    justify-content: flex-end;
}

.empty {
    color: #5c6690;
    margin: auto;
}

.dish {
    width: 190px;
    height: 14px;
    margin: 2px auto 0;
    border: 3px solid #4de1ff;
    border-top: none;
    border-radius: 0 0 50% 50%;
    box-shadow: 0 4px 10px rgba(77,225,255,0.3);
}

.code {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.85em;
    color: #4de1ff;
    margin-top: 10px;
    background: #0b0e1a;
    border: 1px solid #2b3358;
    border-radius: 6px;
    padding: 4px 8px;
    display: inline-block;
}

.code::before {
    content: ">>> ";
    color: #5c6690;
}

.msg {
    margin-top: 12px;
    padding: 10px;
    border-radius: 10px;
    text-align: center;
    font-weight: 600;
    color: #e6e9f5;
    border: 2px solid;
    background: #151a2e;
}

.msg.info {
    border-color: #4de1ff;
}

.msg.good {
    border-color: #3ddc84;
    color: #3ddc84;
    box-shadow: 0 0 14px rgba(61,220,132,0.35);
}

.msg.bad {
    border-color: #ff4d6d;
    color: #ff8fa3;
    box-shadow: 0 0 14px rgba(255,77,109,0.35);
}

.score {
    display: flex;
    justify-content: center;
    gap: 12px;
    margin-top: 10px;
    font-family: 'Press Start 2P', monospace;
    font-size: 0.65em;
}

.score div {
    background: #151a2e;
    border: 2px solid #2b3358;
    border-radius: 8px;
    padding: 8px 12px;
}

.score .ok {
    color: #3ddc84;
}

.score .ko {
    color: #ff4d6d;
}

button {
    transition: transform 0.08s, box-shadow 0.15s !important;
}

button:hover {
    box-shadow: 0 0 12px rgba(255,176,32,0.4) !important;
}

button:active {
    transform: translateY(2px);
}

footer {
    opacity: 0.5;
}

/* the countdown above the scene */
.clock {
    position: relative;
    width: min(900px, calc(100vw - 40px));
    height: 28px;
    margin: 0 auto;
    background: #151a2e;
    border: 2px solid #2b3358;
    border-radius: 8px;
    overflow: hidden;
}

.clock .bar {
    height: 100%;
    background: linear-gradient(90deg, #4de1ff, #ffb020);
    animation: drain 1s linear forwards;
}

@keyframes drain {
    from {
        width: var(--from);
    }
    to {
        width: var(--to);
    }
}

.clock span {
    position: absolute;
    inset: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    font-family: 'Press Start 2P', monospace;
    font-size: 0.65em;
    color: #ffffff;
}

.clock.low {
    border-color: #ff4d6d;
}

.clock.low .bar {
    background: #ff4d6d;
}

.clock.low span {
    color: #ff8fa3;
}

.sim.over .scene {
    opacity: 0.4;
    filter: grayscale(0.6);
}

@media (max-width: 700px) {
    .scene {
        grid-template-columns: 1fr;
    }
}
"""

HEAD = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
        'family=Press+Start+2P&family=JetBrains+Mono&display=swap">')


def theme():
    colors = {
        "body_background_fill": "#0b0e1a",
        "body_text_color": "#e6e9f5",
        "body_text_color_subdued": "#8a93b8",
        "background_fill_primary": "#151a2e",
        "background_fill_secondary": "#11152a",
        "block_background_fill": "#151a2e",
        "block_border_color": "#2b3358",
        "block_label_text_color": "#8a93b8",
        "block_title_text_color": "#e6e9f5",
        "border_color_primary": "#2b3358",
        "button_secondary_background_fill": "#1c2240",
        "button_secondary_background_fill_hover": "#252c52",
        "button_secondary_text_color": "#e6e9f5",
        "button_secondary_border_color": "#2b3358",
        "button_primary_background_fill": "#ffb020",
        "button_primary_background_fill_hover": "#ffc451",
        "button_primary_text_color": "#0b0e1a",
        "button_primary_border_color": "#ffb020",
        "link_text_color": "#4de1ff",
        "color_accent_soft": "#252c52"
    }
    both = {**colors, **{k + "_dark": v for k, v in colors.items()}}
    base = gr.themes.Base(primary_hue="amber", neutral_hue="slate",
                          font=[gr.themes.GoogleFont("Rubik"), "sans-serif"])

    return base.set(**both)


ABOUT = """
**How it works**
- The **line** is a **queue**: customers join at the back,
  the one at the **front** is served first.
- The **plate** is a **stack**: each pancake goes on the **top**, **Undo** removes the top one.
- A ticket is read **top to bottom**, but the first pancake you add ends up at the **bottom**,
  so build each order **from the bottom up**.
- A **👑 VIP** turns the line into a **priority queue**:
  they go ahead of every regular customer.
- You have **10 seconds** per order, and **1 second less** after each correct serve (down to 2).
  If the clock runs out, it's **game over**.
"""


def build_app():
    with gr.Blocks(title="Pancake Stack") as demo:
        gr.Markdown("# 🥞 Pancake Stack\n"
                    "Serve the customers in line by stacking their pancakes.")
        state = gr.State()
        clock = gr.HTML()
        scene = gr.HTML()
        timer = gr.Timer(1)

        with gr.Row():
            flavor_buttons = {f: gr.Button(f"{game.EMOJI[f]} {f}") for f in game.FLAVORS}
        with gr.Row():
            undo_btn = gr.Button("↩️ Undo")
            serve_btn = gr.Button("🛎️ Serve", variant="primary")
            restart_btn = gr.Button("🔄 Restart")

        with gr.Accordion("How it works", open=False):
            gr.Markdown(ABOUT)

        quiet = {"show_progress": "hidden"}

        for flavor, button in flavor_buttons.items():
            button.click(on_add(flavor), state, [state, scene], **quiet)
        undo_btn.click(on_undo, state, [state, scene], **quiet)
        serve_btn.click(on_serve, state, [state, scene, clock], **quiet)
        restart_btn.click(start, None, [state, scene, clock], **quiet)
        timer.tick(on_tick, state, [state, scene, clock], **quiet)
        demo.load(start, None, [state, scene, clock])

    return demo


demo = build_app()

if __name__ == "__main__":
    demo.launch(css=CSS, theme=theme(), head=HEAD)
