My FastBox Logistics Simulator

This is my Python-based logistics simulator implementation for a fictional delivery company called FastBox. I designed this program to simulate one day of delivery operations, handle dynamic conditions, and output detailed statistics, an efficiency report, and an interactive ASCII visualization map.


Features I Implemented

1. Manual JSON Parsing: I built a custom recursive descent parser from scratch to load coordinates and structures from data.json without using Python's built-in json library.
2. Euclidean Distance Routing: My code calculates Euclidean distances to assign packages to the nearest agent and track total travel distances.
3. Report Generation: I calculated total distance, packages delivered, and efficiency scores to determine the most efficient agent.
4. Random Delivery Delays: I added an optional feature to dynamically simulate traffic delays based on travel distances.
5. ASCII Route Visualization: I implemented Bresenham's Line Algorithm to trace agent paths on an ASCII grid map, overlaying warehouses, agent starting points, and destinations.
6. Dynamic Agent Joining: I added support for joining an agent mid-day at a specific package threshold index.
7. Export to CSV: I added a feature to export the best performer's stats to a CSV file.


How My Code Works

1. Parsing Input: I manually read the input JSON file and parse the coordinates for warehouses, agents, and packages.
2. Package Assignment: I loop through the package list, compute the Euclidean distance between each package's warehouse and all active agents' starting locations, and assign the package to the closest agent.
3. Mid-day Agent Joining: If specified, a new agent joins the active workforce when the package index reaches their threshold, taking part in subsequent assignments.
4. Route Simulation: Once assigned, agents travel to complete their deliveries:
   Chained (Default): Agents move sequentially: Warehouse -> Destination -> Next Warehouse -> Next Destination.
   Separate Trips: Agents return to their base after each delivery: Warehouse -> Destination -> Start Base.
5. Report Generation: I calculate the total distance and efficiency score (distance per package) for each agent, identifying the best_agent (lowest non-zero efficiency score).
6. Saving and Exporting: The report is serialized manually to a JSON file, and the best agent's stats are exported to a CSV file (if requested).
7. ASCII Visualizer: If enabled, it maps coordinates, draws path lines for each agent using Bresenham's algorithm, and marks Warehouses (W), Agent Starts (A), and Delivery Destinations (D).


My Approach

I modeled the system using coordinate-aware classes (Location, Agent, Package) to keep distance calculations and route logs modular and clean.
To strictly meet assignment requirements, I wrote my own recursive descent JSON parser and custom JSON serializer, avoiding standard serialization libraries entirely.
For the visualization bonus, rather than just printing static points on a grid, I implemented Bresenham's line algorithm to draw background trails showing the exact paths agents traveled, keeping landmarks (A, W, D) clear on top.


My Assumptions

1. Tie-Breaking: If agents tie for warehouse distance or efficiency scores, the agent with the lexicographically smaller ID (e.g., A1 over A2) takes precedence.
2. Routing Order:
   Under the Chained strategy, agents complete deliveries sequentially without returning to base in between.
   Under the Separate Trips strategy, agents must travel back to their starting base coordinates after completing each package delivery.
3. Dynamic Agent Joining: A mid-day agent joins the active fleet at the specified package threshold index. If the threshold is equal to or higher than the package count, the agent still joins the workforce at the end of the day and is reported with 0 packages and 0 distance.


How to Run My Simulator

Basic Run:
python delivery_system.py -i base_case.json -o report.json

With Delays, Route Visualization, and CSV Export:
python delivery_system.py -i base_case.json -o report.json -d -v -e report.csv

With a Dynamic Agent Joining Mid-Day:
python delivery_system.py -i base_case.json -o report.json -v --new-agent A4 1 1 2

CLI Arguments:
-i, --input (Required): Path to the input JSON file.
-o, --output (Default: report.json): Path to save the JSON output report.
-s, --strategy (Choices: chained, separate_trips): Routing strategy.
-v, --visualize: Show the ASCII map and path logs.
-d, --delay: Simulate traffic/delivery delays.
-e, --export-csv: Path to export best agent metrics to CSV.
--new-agent ID X Y THRESHOLD: Add a dynamic agent mid-day (e.g. A4 50 50 3).
