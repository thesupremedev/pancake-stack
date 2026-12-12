# Tests for the Pancake Stack rules. Run: python test_game.py

import game


def fresh(vips=False):
    return game.new_game(seed=1, vips=vips)  # fixed seed: same customers every time


# Add pancakes the right way: bottom of the ticket first.
def build(state, order):
    for flavor in reversed(order):
        game.add_pancake(state, flavor)


# unit tests
def test_start_with_full_line_and_empty_plate():
    state = fresh()
    assert len(state["line"]) == game.LINE_SIZE
    assert state["plate"] == []


def test_plate_is_a_stack():
    state = fresh()
    game.add_pancake(state, "Plain")
    game.add_pancake(state, "Chocolate")
    assert state["plate"] == ["Plain", "Chocolate"]   # Chocolate is on top
    game.undo(state)
    assert state["plate"] == ["Plain"]                # undo removed the TOP


def test_line_is_a_queue():
    state = fresh()
    first, second = state["line"][0], state["line"][1]
    build(state, first["order"])
    game.serve(state)
    assert game.front(state) is second                # first in, first out
    assert len(state["line"]) == game.LINE_SIZE       # a new customer joined the back


def test_ticket_is_read_top_to_bottom():
    assert game.matches(["Plain", "Chocolate"], ["Chocolate", "Plain"])
    assert not game.matches(["Chocolate", "Plain"], ["Chocolate", "Plain"])


def test_correct_order_is_served():
    state = fresh()
    build(state, game.front(state)["order"])
    game.serve(state)
    assert state["served"] == 1
    assert state["plate"] == []
    assert state["result"] == "good"


def test_wrong_order_keeps_customer_and_plate():
    state = fresh()
    customer = game.front(state)
    order = customer["order"]
    
    for flavor in order:                  # the classic mistake: top first
        game.add_pancake(state, flavor)

    if order == order[::-1]:              # if same both ways, add one more to make it wrong
        game.add_pancake(state, "Plain")

    game.serve(state)
    assert game.front(state) is customer  # still waiting
    assert state["plate"] != []           # you can undo and fix it
    assert state["mistakes"] == 1
    assert state["result"] == "bad"


def test_vip_cuts_ahead_of_regulars_only():
    state = fresh(vips=True)
    old_vip = {
        "emoji": "🐻", 
        "name": "Old", 
        "order": ["Plain"], 
        "vip": True
    }
    state["line"].appendleft(old_vip)               # a VIP already at the front
    state["rng"].random = lambda: 0.0               # force the next customer to be a VIP
    new_vip = game.add_customer(state)
    assert state["line"][0] is old_vip              # VIPs keep their own order
    assert state["line"][1] is new_vip              # but go ahead of regulars
    assert not any(c["vip"] for c in list(state["line"])[2:])


def test_running_out_of_time_ends_the_game():
    state = fresh()

    for _ in range(game.START_TIME - 1):
        game.tick(state)

    assert not state["game_over"]                   # one second left
    game.tick(state)
    assert state["game_over"] and state["time_left"] == 0

    game.add_pancake(state, "Plain")                # nothing works after game over
    assert state["plate"] == []


def test_correct_serve_lowers_the_time_limit():
    state = fresh()
    game.tick(state)
    build(state, game.front(state)["order"])
    game.serve(state)
    assert state["time_limit"] == game.START_TIME - 1
    assert state["time_left"] == game.START_TIME - 1  # the clock restarted


# boundary tests
def test_plate_cannot_go_over_max():
    state = fresh()

    for _ in range(game.MAX_PLATE + 2):
        game.add_pancake(state, "Plain")
        
    assert len(state["plate"]) == game.MAX_PLATE


def test_orders_have_valid_sizes_and_flavors():
    state = fresh()

    for _ in range(50):
        game.add_customer(state)

    for customer in state["line"]:
        assert game.ORDER_SIZES[0] <= len(customer["order"]) <= game.ORDER_SIZES[1]
        assert all(f in game.FLAVORS for f in customer["order"])


def test_serve_many_customers_in_a_row():
    state = fresh()

    for _ in range(20):
        build(state, game.front(state)["order"])
        game.serve(state)

    assert state["served"] == 20 and state["mistakes"] == 0
    assert state["time_limit"] == game.MIN_TIME      # never goes below the minimum


# negative tests
def test_undo_on_empty_plate_does_not_crash():
    state = fresh()
    game.undo(state)
    assert state["plate"] == [] and state["result"] == "bad"


def test_serving_empty_plate_is_not_a_mistake():
    state = fresh()
    game.serve(state)
    assert state["mistakes"] == 0 and state["served"] == 0


def test_wrong_serve_does_not_reset_the_clock():
    state = fresh()
    game.tick(state)

    for _ in range(4):                               # orders are at most 3 tall, so this is wrong
        game.add_pancake(state, "Plain")

    game.serve(state)
    assert state["mistakes"] == 1
    assert state["time_left"] == game.START_TIME - 1


def test_unknown_flavor_is_ignored():
    state = fresh()
    game.add_pancake(state, "Broccoli")
    assert state["plate"] == []


if __name__ == "__main__":
    tests = [value for name, value in list(globals().items()) if name.startswith("test_")]
    
    for test in tests:
        test()
    
    print(f"All {len(tests)} tests passed!")