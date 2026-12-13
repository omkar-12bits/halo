"""Freeze disjoint animation briefs by scene family and edit chain."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

FAMILIES = {
    "train": {
        "packet_flow": {
            "create": [
                ("Show a red packet crossing fixed nodes A, B, C from left to right, then a green acknowledgement returning from C to A.", ["nodes:A,B,C", "red:right", "green:left", "order:red_then_green"]),
                ("Show a blue packet visiting three fixed servers in left-to-right order, pausing briefly at each server.", ["servers:3", "blue:right", "order:left_middle_right"]),
                ("Animate two orange requests moving from a client on the left to a service on the right, one after the other.", ["client:left", "service:right", "orange:right", "order:sequential"]),
            ],
            "edit": [
                ("Change only the returning acknowledgement from green to yellow; keep the nodes, labels, forward red packet, and timing unchanged.", ["ack:yellow", "preserve:nodes,labels,forward,timing"]),
                ("Make the red packet pause at B for one second; preserve node layout, labels, packet direction, and green return.", ["pause:B,1s", "preserve:nodes,labels,direction,return"]),
                ("Change the forward packet to blue; preserve its route and the green return, including all node positions.", ["forward:blue", "preserve:route,return,nodes"]),
            ],
        },
        "timeline": {
            "create": [
                ("Draw a horizontal timeline with Start, Build, Finish in that order; reveal a moving white marker from Start to Finish.", ["labels:Start,Build,Finish", "marker:right"]),
                ("Show three milestones Idea, Draft, Release appearing left to right, then move a yellow pointer across them.", ["labels:Idea,Draft,Release", "order:left_to_right", "pointer:right"]),
                ("Show a countdown from 3 to 1 along a horizontal line, with a dot moving toward a Finish marker.", ["labels:3,2,1,Finish", "dot:right"]),
            ],
            "edit": [
                ("Change only the middle milestone label to Review; preserve the first and last labels, their positions, and the marker motion.", ["middle:Review", "preserve:ends,positions,motion"]),
                ("Make the timeline marker blue; preserve its left-to-right route and every milestone label.", ["marker:blue", "preserve:route,labels"]),
                ("Add a short pause at the middle milestone; keep the timeline geometry, labels, and travel direction.", ["pause:middle", "preserve:geometry,labels,direction"]),
            ],
        },
    },
    "dev": {
        "queue": {
            "create": [
                ("Show three labeled jobs entering a queue from the left and one job leaving to the right.", ["jobs:3", "enter:right", "leave:right"]),
                ("Animate a FIFO queue: A enters before B, then A exits before B.", ["order:enter_A_B", "order:exit_A_B"]),
                ("Show a red job joining two waiting blue jobs, with all jobs moving one slot forward when the first leaves.", ["red:joins", "blue:2", "shift:forward"]),
            ],
            "edit": [
                ("Change only the new job's color from red to yellow; preserve the two blue jobs, slot locations, and exit order.", ["new:yellow", "preserve:blue_jobs,slots,exit_order"]),
                ("Make the first job pause before exiting; keep the other jobs, queue labels, and FIFO order unchanged.", ["pause:first", "preserve:others,labels,FIFO"]),
                ("Move the queue label below the boxes; preserve all boxes, job colors, and job motion.", ["label:below", "preserve:boxes,colors,motion"]),
            ],
        },
        "pendulum": {
            "create": [
                ("Show a pendulum bob swinging from left to right and back while the pivot stays fixed.", ["pivot:fixed", "bob:left_right_left"]),
                ("Draw a pendulum that begins on the right and crosses the vertical center before reaching the left.", ["bob:right_center_left", "pivot:fixed"]),
                ("Show two swings of a yellow pendulum bob, returning to its starting side at the end.", ["bob:yellow", "swings:2", "return:start"]),
            ],
            "edit": [
                ("Change only the bob to green; preserve the pivot, rod length, and swing direction.", ["bob:green", "preserve:pivot,rod,direction"]),
                ("Make the swing slower while preserving the pivot, bob color, and left-right-left path.", ["duration:longer", "preserve:pivot,color,path"]),
                ("Add a small fixed label Pivot above the hinge; preserve the bob and its motion.", ["label:Pivot", "preserve:bob,motion"]),
            ],
        },
    },
    "test": {
        "binary_search": {
            "create": [
                ("Show a row of seven sorted numbers and visibly narrow a search interval toward the middle value.", ["numbers:7,sorted", "interval:shrinks"]),
                ("Animate a search interval moving to the right half after rejecting a left-side midpoint.", ["interval:right_half", "midpoint:rejected"]),
                ("Highlight successive midpoints in a sorted row until the target is found.", ["midpoints:successive", "target:found"]),
            ],
            "edit": [
                ("Change only the target value to the rightmost number; preserve the row and number positions, but update the interval path.", ["target:rightmost", "preserve:row,positions"]),
                ("Make rejected cells gray instead of red; preserve labels, search order, and final target highlight.", ["rejected:gray", "preserve:labels,order,target"]),
                ("Add a fixed Search label above the row; preserve the numbers and interval animation.", ["label:Search", "preserve:numbers,interval"]),
            ],
        },
        "orbit": {
            "create": [
                ("Show a small planet completing one clockwise orbit around a fixed central star.", ["star:fixed", "planet:clockwise", "orbit:one"]),
                ("Animate two planets on separate circular paths, with the inner planet completing a lap first.", ["planets:2", "inner:first"]),
                ("Show a blue moon moving halfway around a fixed gray planet while the planet remains still.", ["moon:blue", "arc:half", "planet:fixed"]),
            ],
            "edit": [
                ("Reverse only the orbit direction; preserve the star, orbit radius, planet color, and duration.", ["planet:counterclockwise", "preserve:star,radius,color,duration"]),
                ("Change the orbiting planet to yellow; preserve its path, clockwise direction, and the fixed star.", ["planet:yellow", "preserve:path,direction,star"]),
                ("Make the orbit radius larger; preserve the star position, planet color, and clockwise motion.", ["radius:larger", "preserve:star,color,direction"]),
            ],
        },
        "traffic_light": {
            "create": [
                ("Show a traffic signal changing red, then amber, then green, with only one lamp lit at a time.", ["order:red_amber_green", "lit:one"]),
                ("Animate a pedestrian crossing only after the signal turns green.", ["signal:green_before_cross", "pedestrian:moves"]),
                ("Show cars waiting at red and moving right only when the light becomes green.", ["cars:wait_red", "cars:right_on_green"]),
            ],
            "edit": [
                ("Extend the amber phase; preserve lamp order, housing position, and one-lit-at-a-time behavior.", ["amber:longer", "preserve:order,housing,one_lit"]),
                ("Change the signal housing to blue; preserve lamp colors, sequence, and positions.", ["housing:blue", "preserve:lamps,sequence,positions"]),
                ("Add a fixed Stop label beside the red phase; preserve all lamp timing and colors.", ["label:Stop", "preserve:timing,colors"]),
            ],
        },
        "sorting_bars": {
            "create": [
                ("Show four bars swapping positions until their heights increase left to right.", ["bars:4", "order:ascending", "motion:swap"]),
                ("Animate one bubble-sort pass in which the tallest bar moves to the far right.", ["sort:bubble_pass", "tallest:right"]),
                ("Highlight two neighboring bars before they exchange positions.", ["highlight:before_swap", "bars:neighbors"]),
            ],
            "edit": [
                ("Change only the active comparison highlight from yellow to purple; preserve bar heights and swap order.", ["highlight:purple", "preserve:heights,order"]),
                ("Slow the final swap; preserve all bar heights, colors, and final ascending order.", ["final_swap:slower", "preserve:heights,colors,order"]),
                ("Add a fixed Sorted label after the swaps; preserve every bar and the sorting sequence.", ["label:Sorted", "preserve:bars,sequence"]),
            ],
        },
        "water_cycle": {
            "create": [
                ("Show a blue drop rising from water to a cloud, then falling back as rain.", ["drop:up_then_down", "cloud:fixed"]),
                ("Animate evaporation upward from a pool before condensation appears in a cloud.", ["order:evaporation_condensation", "evaporation:up"]),
                ("Show rain falling from a cloud into a lake, with the cloud remaining in place.", ["rain:down", "cloud:fixed", "lake:bottom"]),
            ],
            "edit": [
                ("Make the returning rain green; preserve cloud, lake, upward blue drop, and phase order.", ["rain:green", "preserve:cloud,lake,upward,order"]),
                ("Move the cloud farther right; preserve the lake, drop color, and upward-then-downward sequence.", ["cloud:right", "preserve:lake,color,sequence"]),
                ("Add a fixed Rain label beneath the cloud; preserve drop path and all other objects.", ["label:Rain", "preserve:path,objects"]),
            ],
        },
        "circuit": {
            "create": [
                ("Show a battery, switch and lamp in a loop; the lamp lights only after the switch closes.", ["battery,switch,lamp", "order:close_then_light"]),
                ("Animate a yellow charge marker moving clockwise around a fixed rectangular circuit.", ["charge:clockwise", "circuit:fixed"]),
                ("Show a switch opening and a lit bulb turning off afterward.", ["order:open_then_off", "bulb:off"]),
            ],
            "edit": [
                ("Change only the charge marker to cyan; preserve the circuit components and clockwise route.", ["charge:cyan", "preserve:components,route"]),
                ("Delay the bulb lighting by one second after the switch closes; preserve wire layout and component labels.", ["delay:1s", "preserve:wires,labels"]),
                ("Move the Battery label below the battery; preserve the circuit geometry, switch action, and lamp behavior.", ["label:below", "preserve:geometry,switch,lamp"]),
            ],
        },
    },
}


def build() -> None:
    data_dir = ROOT / "data"
    data_dir.mkdir(exist_ok=True)
    groups = {}
    for split, families in FAMILIES.items():
        rows = []
        for family, modes in families.items():
            if family in groups:
                raise ValueError(f"Family appears in two splits: {family}")
            groups[family] = split
            for mode, items in modes.items():
                for index, (brief, checks) in enumerate(items, start=1):
                    row = {
                        "case_id": f"{family}_{mode}_{index:02d}",
                        "group_id": family,
                        "mode": mode,
                        "brief": brief,
                        "duration_range_seconds": [5, 15],
                        "required_checks": checks,
                        "previous_source": f"fixtures/{family}.py" if mode == "edit" else None,
                        "provenance": "hand-authored for this submission",
                    }
                    rows.append(row)
        path = data_dir / f"{split}.jsonl"
        path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows))
        sys.stdout.write(f"{path}: {len(rows)} rows, {len(families)} disjoint families\n")


if __name__ == "__main__":
    build()
