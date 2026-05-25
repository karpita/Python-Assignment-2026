#!/usr/bin/env python3
import sys
import os
import math
import csv
import random

# Manual JSON parser function
def parse_json_manual(text):
    text = text.strip()
    pos = 0
    
    def skip_whitespace():
        nonlocal pos
        while pos < len(text) and text[pos] in " \t\n\r":
            pos += 1

    def parse_value():
        nonlocal pos
        skip_whitespace()
        if pos >= len(text):
            return None
        
        char = text[pos]
        if char == '{':
            return parse_object()
        elif char == '[':
            return parse_array()
        elif char == '"':
            return parse_string()
        elif char == '-' or char.isdigit():
            return parse_number()
        elif text[pos:pos+4] == "true":
            pos += 4
            return True
        elif text[pos:pos+5] == "false":
            pos += 5
            return False
        elif text[pos:pos+4] == "null":
            pos += 4
            return None
        else:
            raise ValueError(f"Invalid character '{char}' at position {pos}")

    def parse_string():
        nonlocal pos
        pos += 1  # skip starting quote
        start = pos
        while pos < len(text) and text[pos] != '"':
            if text[pos] == '\\':
                pos += 2
            else:
                pos += 1
        val = text[start:pos]
        pos += 1  # skip ending quote
        return val

    def parse_number():
        nonlocal pos
        start = pos
        if text[pos] == '-':
            pos += 1
        while pos < len(text) and (text[pos].isdigit() or text[pos] in ".eE+-"):
            pos += 1
        num_str = text[start:pos]
        if '.' in num_str or 'e' in num_str or 'E' in num_str:
            return float(num_str)
        return int(num_str)

    def parse_object():
        nonlocal pos
        pos += 1  # skip '{'
        obj = {}
        skip_whitespace()
        if pos < len(text) and text[pos] == '}':
            pos += 1
            return obj
        while True:
            skip_whitespace()
            key = parse_string()
            skip_whitespace()
            if pos >= len(text) or text[pos] != ':':
                raise ValueError(f"Expected ':' at position {pos}")
            pos += 1  # skip ':'
            val = parse_value()
            obj[key] = val
            skip_whitespace()
            if pos < len(text) and text[pos] == '}':
                pos += 1
                break
            elif pos < len(text) and text[pos] == ',':
                pos += 1
            else:
                raise ValueError(f"Expected ',' or '}}' at position {pos}")
        return obj

    def parse_array():
        nonlocal pos
        pos += 1  # skip '['
        arr = []
        skip_whitespace()
        if pos < len(text) and text[pos] == ']':
            pos += 1
            return arr
        while True:
            val = parse_value()
            arr.append(val)
            skip_whitespace()
            if pos < len(text) and text[pos] == ']':
                pos += 1
                break
            elif pos < len(text) and text[pos] == ',':
                pos += 1
            else:
                raise ValueError(f"Expected ',' or ']' at position {pos}")
        return arr

    return parse_value()


# Convert python dictionary to structured JSON string
def serialize_json_manual(val, indent=0):
    spacing = " " * indent
    next_spacing = " " * (indent + 4)
    
    if val is None:
        return "null"
    elif isinstance(val, bool):
        return "true" if val else "false"
    elif isinstance(val, (int, float)):
        return str(val)
    elif isinstance(val, str):
        return f'"{val}"'
    elif isinstance(val, list):
        if not val:
            return "[]"
        if all(isinstance(x, (int, float)) for x in val) and len(val) <= 3:
            return "[" + ", ".join(str(x) for x in val) + "]"
        
        items = [serialize_json_manual(item, indent + 4) for item in val]
        return "[\n" + ",\n".join(next_spacing + item for item in items) + "\n" + spacing + "]"
    elif isinstance(val, dict):
        if not val:
            return "{}"
        parts = []
        for k, v in val.items():
            v_str = serialize_json_manual(v, indent + 4)
            parts.append(f'"{k}": {v_str}')
        return "{\n" + ",\n".join(next_spacing + part for part in parts) + "\n" + spacing + "}"
    raise TypeError(f"Type {type(val)} is not serializable to JSON")


# Store locations
class Location:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)

    # Euclidean distance calculation
    def calculate_distance(self, other):
        return math.sqrt((self.x - other.x) ** 2 + (self.y - other.y) ** 2)

    def __str__(self):
        return f"({self.x}, {self.y})"


# Store agent statistics
class Agent:
    def __init__(self, agent_id, start_x, start_y):
        self.id = agent_id
        self.start_location = Location(start_x, start_y)
        self.current_location = Location(start_x, start_y)
        self.packages = []
        self.total_distance = 0.0
        self.history = [f"Start at {self.start_location}"]
        self.delay = 0.0
        self.route_path = [Location(start_x, start_y)]

    def move_to(self, target_location, description, simulate_delay=False):
        distance = self.current_location.calculate_distance(target_location)
        self.total_distance += distance
        self.current_location = target_location
        self.history.append(f"{description} to {target_location} (Dist: {distance:.2f})")
        self.route_path.append(target_location)
        
        if simulate_delay:
            self.delay += distance * random.uniform(0.1, 0.4)

    def get_efficiency(self):
        if not self.packages:
            return 0.0
        return self.total_distance / len(self.packages)


# Store package statistics
class Package:
    def __init__(self, package_id, warehouse_id, dest_x, dest_y):
        self.id = package_id
        self.warehouse_id = warehouse_id
        self.destination = Location(dest_x, dest_y)


# Load data and handle different JSON formats
def load_input_data(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        file_content = f.read()
    
    data = parse_json_manual(file_content)

    warehouses = {}
    agents = {}
    packages = []

    # Parse warehouses
    raw_warehouses = data.get("warehouses", {})
    if isinstance(raw_warehouses, list):
        for wh in raw_warehouses:
            warehouses[wh["id"]] = Location(wh["location"][0], wh["location"][1])
    elif isinstance(raw_warehouses, dict):
        for wh_id, coords in raw_warehouses.items():
            warehouses[wh_id] = Location(coords[0], coords[1])

    # Parse agents
    raw_agents = data.get("agents", {})
    if isinstance(raw_agents, list):
        for ag in raw_agents:
            agents[ag["id"]] = Agent(ag["id"], ag["location"][0], ag["location"][1])
    elif isinstance(raw_agents, dict):
        for ag_id, coords in raw_agents.items():
            agents[ag_id] = Agent(ag_id, coords[0], coords[1])

    # Parse packages
    raw_packages = data.get("packages", [])
    for pkg in raw_packages:
        pkg_id = pkg["id"]
        wh_id = pkg.get("warehouse") or pkg.get("warehouse_id")
        dest = pkg["destination"]
        packages.append(Package(pkg_id, wh_id, dest[0], dest[1]))

    return warehouses, agents, packages


# Assign packages and run routes
def run_simulation(warehouses, agents, packages, routing_strategy="chained", simulate_delay=False, new_agent_data=None):
    active_agents = dict(agents)
    new_agent_added = False
    new_agent_id = None
    new_agent_threshold = -1
    
    if new_agent_data:
        new_agent_id, nx, ny, new_agent_threshold = new_agent_data
        new_agent = Agent(new_agent_id, nx, ny)

    # Assign packages to closest agent
    for index, pkg in enumerate(packages):
        w_loc = warehouses[pkg.warehouse_id]
        
        # Check if mid-day agent joins
        if new_agent_data and index == new_agent_threshold and not new_agent_added:
            active_agents[new_agent_id] = new_agent
            new_agent_added = True
            print(f"[Info] Agent {new_agent_id} has joined the operations mid-day!")

        closest_agent = None
        min_distance = float("inf")
        
        for agent_id, agent in active_agents.items():
            dist = agent.start_location.calculate_distance(w_loc)
            if dist < min_distance:
                min_distance = dist
                closest_agent = agent
            elif dist == min_distance:
                if closest_agent is None or agent_id < closest_agent.id:
                    closest_agent = agent
                    
        if closest_agent:
            closest_agent.packages.append(pkg)

    # Ensure dynamic agent joins operations even if threshold was not met during assignment
    if new_agent_data and not new_agent_added:
        active_agents[new_agent_id] = new_agent
        new_agent_added = True
        print(f"[Info] Agent {new_agent_id} has joined the operations mid-day!")

    # Run agent movements
    for agent in active_agents.values():
        if not agent.packages:
            continue

        if routing_strategy == "separate_trips":
            for pkg in agent.packages:
                w_loc = warehouses[pkg.warehouse_id]
                d_loc = pkg.destination
                agent.move_to(w_loc, f"Pickup {pkg.id}", simulate_delay)
                agent.move_to(d_loc, f"Deliver {pkg.id}", simulate_delay)
                agent.move_to(agent.start_location, "Return to base", simulate_delay)
        else:
            for pkg in agent.packages:
                w_loc = warehouses[pkg.warehouse_id]
                d_loc = pkg.destination
                agent.move_to(w_loc, f"Pickup {pkg.id}", simulate_delay)
                agent.move_to(d_loc, f"Deliver {pkg.id}", simulate_delay)

    return active_agents


# Calculate results and find best agent
def generate_report(agents):
    report = {}
    min_efficiency = float("inf")
    best_agent_id = None

    for agent_id, agent in sorted(agents.items()):
        num_pkg = len(agent.packages)
        efficiency = agent.get_efficiency()
        
        report[agent_id] = {
            "packages_delivered": num_pkg,
            "total_distance": round(agent.total_distance, 2),
            "efficiency": round(efficiency, 2)
        }

        # Check for best agent
        if num_pkg > 0:
            if efficiency < min_efficiency:
                min_efficiency = efficiency
                best_agent_id = agent_id
            elif abs(efficiency - min_efficiency) < 1e-5:
                if best_agent_id is None or agent_id < best_agent_id:
                    best_agent_id = agent_id

    report["best_agent"] = best_agent_id
    return report


# Save results to report.json
def save_report_to_json(report, file_path):
    serialized_str = serialize_json_manual(report)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(serialized_str)


# Export best agent to CSV
def export_to_csv(report, file_path):
    best_agent = report.get("best_agent")
    if not best_agent:
        print("[CSV] No best agent to export.")
        return

    best_stats = report[best_agent]
    with open(file_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Metric", "Value"])
        writer.writerow(["Best Agent ID", best_agent])
        writer.writerow(["Packages Delivered", best_stats["packages_delivered"]])
        writer.writerow(["Total Distance", best_stats["total_distance"]])
        writer.writerow(["Efficiency Score", best_stats["efficiency"]])
    print(f"[CSV] Top performer stats exported successfully to {file_path}")


# ASCII Visualization Map
def print_ascii_visualization(warehouses, agents, width=50, height=15):
    all_locations = list(warehouses.values())
    for agent in agents.values():
        all_locations.append(agent.start_location)
        for pkg in agent.packages:
            all_locations.append(pkg.destination)

    if not all_locations:
        return

    xs = [loc.x for loc in all_locations]
    ys = [loc.y for loc in all_locations]
    min_x, max_x = min(xs) - 2, max(xs) + 2
    min_y, max_y = min(ys) - 2, max(ys) + 2

    span_x = max(1.0, max_x - min_x)
    span_y = max(1.0, max_y - min_y)

    grid = [["." for _ in range(width)] for _ in range(height)]

    def map_to_grid(loc):
        col = int(((loc.x - min_x) / span_x) * (width - 1))
        row = int((1.0 - ((loc.y - min_y) / span_y)) * (height - 1))
        return max(0, min(row, height - 1)), max(0, min(col, width - 1))

    # Helper to draw line using Bresenham's algorithm
    def draw_line(r1, c1, r2, c2, char):
        dr = abs(r2 - r1)
        dc = abs(c2 - c1)
        sr = 1 if r1 < r2 else -1
        sc = 1 if c1 < c2 else -1
        err = dc - dr
        
        r, c = r1, c1
        while True:
            if 0 <= r < height and 0 <= c < width:
                if grid[r][c] == ".":
                    grid[r][c] = char
            if r == r2 and c == c2:
                break
            e2 = 2 * err
            if e2 > -dr:
                err -= dr
                c += sc
            if e2 < dc:
                err += dc
                r += sr

    # 1. Draw paths for all agents (in background)
    for agent_id, agent in agents.items():
        trace_char = agent_id[-1] if agent_id[-1].isdigit() else agent_id[0].lower()
        if len(agent.route_path) > 1:
            for i in range(len(agent.route_path) - 1):
                loc1 = agent.route_path[i]
                loc2 = agent.route_path[i+1]
                r1, c1 = map_to_grid(loc1)
                r2, c2 = map_to_grid(loc2)
                draw_line(r1, c1, r2, c2, trace_char)

    # 2. Draw package destinations
    for agent in agents.values():
        for pkg in agent.packages:
            r, c = map_to_grid(pkg.destination)
            grid[r][c] = "D"

    # 3. Draw warehouses
    for w_id, loc in warehouses.items():
        r, c = map_to_grid(loc)
        grid[r][c] = "W"

    # 4. Draw agent starting locations
    for a_id, agent in agents.items():
        r, c = map_to_grid(agent.start_location)
        grid[r][c] = "A"

    print("\n" + "=" * (width + 4))
    print(" FASTBOX LOGISTICS MAP (A: Agent Start, W: Warehouse, D: Destination)")
    print("=" * (width + 4))
    for row in grid:
        print("| " + "".join(row) + " |")
    print("=" * (width + 4))
    print(" Legend: A = Agent Start, W = Warehouse, D = Destination")
    # list the agent trails
    trails = []
    for agent_id in sorted(agents.keys()):
        trace_char = agent_id[-1] if agent_id[-1].isdigit() else agent_id[0].lower()
        trails.append(f"{agent_id} Route = '{trace_char}'")
    print(" Route Trails: " + ", ".join(trails))
    print("=" * (width + 4))

    print("\n--- Route Activity Logs ---")
    for agent in agents.values():
        print(f"Agent {agent.id} (Distance: {agent.total_distance:.2f}):")
        print(" -> ".join(agent.history))
        if agent.delay > 0:
            print(f"  * Accumulated Delay: {agent.delay:.2f} mins")
        print()


# Main execution block
def main():
    import argparse
    parser = argparse.ArgumentParser(description="Logistics delivery simulator for FastBox.")
    parser.add_argument("-i", "--input", required=True, help="Path to the JSON input file")
    parser.add_argument("-o", "--output", default="report.json", help="Path to save the JSON output report")
    parser.add_argument("-s", "--strategy", choices=["chained", "separate_trips"], default="chained",
                        help="Routing strategy: 'chained' (default) or 'separate_trips'")
    parser.add_argument("-v", "--visualize", action="store_true", help="Visualize coordinates using an ASCII map")
    parser.add_argument("-d", "--delay", action="store_true", help="Add simulated traffic delay to agent travel")
    parser.add_argument("-e", "--export-csv", help="Path to export best agent metrics to CSV")
    
    parser.add_argument("--new-agent", nargs=4, metavar=("ID", "X", "Y", "THRESHOLD"),
                        help="Dynamic agent joining mid-day (e.g. A4 50 50 3)")

    args = parser.parse_args()

    try:
        print(f"[Loader] Manually parsing: {args.input}")
        warehouses, agents, packages = load_input_data(args.input)
        print(f"[Loader] Successfully loaded: {len(warehouses)} warehouses, {len(agents)} agents, {len(packages)} packages.")

        new_agent_data = None
        if args.new_agent:
            new_id, nx, ny, thresh = args.new_agent
            new_agent_data = (new_id, float(nx), float(ny), int(thresh))

        simmed_agents = run_simulation(
            warehouses=warehouses,
            agents=agents,
            packages=packages,
            routing_strategy=args.strategy,
            simulate_delay=args.delay,
            new_agent_data=new_agent_data
        )

        report = generate_report(simmed_agents)
        save_report_to_json(report, args.output)
        print(f"[Success] Saved delivery report to {args.output}")

        if args.visualize:
            print_ascii_visualization(warehouses, simmed_agents)

        if args.export_csv:
            export_to_csv(report, args.export_csv)

    except Exception as e:
        print(f"[Error] Simulator crashed: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
