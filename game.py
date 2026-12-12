# Pancake Stack game rules: the queue, the stack and the priority line.

import random
from collections import deque

FLAVORS = {
    "Plain": "#e3a857",
    "Chocolate": "#7a4a2b",
    "Strawberry": "#f38fb0",
    "Blueberry": "#6d6fd3"
}

EMOJI = {
    "Plain": "🥞",
    "Chocolate": "🍫",
    "Strawberry": "🍓",
    "Blueberry": "🫐"
}

CUSTOMERS = [
    ("🐻", "Bear"),
    ("🐼", "Panda"),
    ("🦊", "Fox"),
    ("🐸", "Frog"),
    ("🐱", "Cat"),
    ("🐰", "Bunny"),
    ("🐨", "Koala"),
    ("🐯", "Tiger")
]

LINE_SIZE = 3           # customers waiting at any time
MAX_PLATE = 5           # tallest stack the plate can hold
ORDER_SIZES = (2, 3)
VIP_CHANCE = 0.25       # chance that a new customer is a VIP
START_TIME = 10         # seconds for the first order
MIN_TIME = 2            # the time limit never goes below this


# Start the simulator. Everything is kept in one dictionary.
def new_game(seed=None, vips=True):
    state = {
        "rng": random.Random(seed),
        "vips": vips,      # can VIP customers show up?
        "line": deque(),   # queue: front is line[0]
        "plate": [],       # stack: top is plate[-1]
        "served": 0,
        "mistakes": 0,
        "time_limit": START_TIME,  # seconds allowed for the current order
        "time_left": START_TIME,
        "game_over": False,
        "message": "Build the order for the customer at the FRONT of the line.",
        "result": "info",  # "info", "good" or "bad": the colour of the message
        "last_code": ""    # the last operation, written as Python
    }

    for _ in range(LINE_SIZE):
        add_customer(state, allow_vip=False)  # the first customers are all regulars

    state["last_code"] = ""

    return state


# Enqueue: a new customer joins the BACK of the line.
# A VIP is different: the line works like a PRIORITY queue, so a VIP goes in
# front of every regular customer (but behind VIPs who were already waiting).
def add_customer(state, allow_vip=True):
    rng = state["rng"]
    waiting = {c["name"] for c in state["line"]}
    choices = [c for c in CUSTOMERS if c[1] not in waiting] or CUSTOMERS  # avoid twins
    emoji, name = rng.choice(choices)
    size = rng.randint(*ORDER_SIZES)
    order = [rng.choice(list(FLAVORS)) for _ in range(size)]  # top to bottom
    vip = allow_vip and state["vips"] and rng.random() < VIP_CHANCE
    customer = {"emoji": emoji, "name": name, "order": order, "vip": vip}

    if vip:
        spot = 0

        while spot < len(state["line"]) and state["line"][spot]["vip"]:
            spot += 1

        state["line"].insert(spot, customer)
        state["last_code"] = f"line.insert({spot}, {name})"
    else:
        state["line"].append(customer)
        state["last_code"] = f"line.append({name})"

    return customer


# The customer at the FRONT of the line (or None).
def front(state):
    if state["line"]:
        return state["line"][0]

    return None


# The plate is stored bottom to top; the ticket is read top to bottom.
def matches(plate, order):
    return plate[::-1] == order


# Push: put a pancake on the TOP of the plate.
def add_pancake(state, flavor):
    if state["game_over"] or flavor not in FLAVORS:
        return state

    if len(state["plate"]) >= MAX_PLATE:
        set_message(state, "The plate is full. Undo or serve it.", "bad")
        return state

    state["plate"].append(flavor)
    state["last_code"] = f'plate.append("{flavor}")'
    set_message(state, f"Added {flavor} to the top.", "info")

    return state


# Pop: take the TOP pancake off. The ones below can't be reached first.
def undo(state):
    if state["game_over"]:
        return state

    if not state["plate"]:
        set_message(state, "The plate is already empty.", "bad")
        return state

    flavor = state["plate"].pop()
    state["last_code"] = "plate.pop()"
    set_message(state, f"Removed {flavor} from the top.", "info")

    return state


# Dequeue: give the plate to the customer at the FRONT of the line.
def serve(state):
    customer = front(state)

    if state["game_over"] or customer is None:
        return state

    if not state["plate"]:
        set_message(state, "Add some pancakes first.", "bad")
        return state

    if matches(state["plate"], customer["order"]):
        state["line"].popleft()
        state["plate"].clear()
        state["served"] += 1
        state["time_limit"] = max(MIN_TIME, state["time_limit"] - 1)
        state["time_left"] = state["time_limit"]  # the clock restarts for the next order
        newcomer = add_customer(state)  # someone new joins the line
        state["last_code"] = "line.popleft(); " + state["last_code"]

        if newcomer["vip"]:
            text = (f"{customer['name']} is happy! "
                    f"VIP {newcomer['name']} cut ahead of the regulars.")
        else:
            text = f"{customer['name']} is happy! A new customer joined the back."

        set_message(state, text, "good")
    else:
        state["mistakes"] += 1
        set_message(state, "Not quite. The first pancake you add ends up at the BOTTOM. "
                           "Try building the ticket from the bottom up.", "bad")

    return state


# One second passes. If the clock reaches 0, the game is over.
def tick(state):
    if state["game_over"]:
        return state

    state["time_left"] -= 1

    if state["time_left"] <= 0:
        state["time_left"] = 0
        state["game_over"] = True
        set_message(state, f"Time's up! Game over. Customers served: {state['served']}. "
                           "Press Restart to play again.", "bad")

    return state


def set_message(state, text, result):
    state["message"] = text
    state["result"] = result