import matplotlib
import matplotlib.pyplot as plt
import pandas as pd
import networkx as nx
import numpy as np
matplotlib.use("Agg")

from flask import Flask, render_template, request

app = Flask(__name__)

@app.route("/")
def index():
    # ==== TASK 1 DRAW MAP ====  

    unit = request.args.get("unit", "km")

    # =====================================
    #   Đọc file ccV

    df = pd.read_csv("27_stations.csv")
    df.columns = df.columns.str.strip()

    # MAP station_code → line

    station_line_map = {
        row["station_code"]: row["line"]
        for _, row in df.iterrows()
    }

    # ====  TASK 1 – DISTANCE DATA (EDGE ATTRIBUTE) ====

    manual_distances = {
        ("EW25", "EW24"): {"km": 1.2},
        ("EW24", "EW23"): {"km": 3.0},
        ("EW23", "EW22"): {"km": 1.6},
        ("EW22", "EW21"): {"km": 1.3},

        ("NS1", "NS2"): {"km": 2.0},
        ("NS2", "NS3"): {"km": 1.5},
        ("NS3", "NS4"): {"km": 1.8},
        ("NS4", "NS5"): {"km": 1.6},

        ("DT8", "DT9"): {"km": 1.0},
        ("DT9", "DT10"): {"km": 0.9},
        ("DT10", "DT11"): {"km": 1.2},
        ("DT11", "DT12"): {"km": 1.3},

        ("TE8", "TE9"): {"km": 1.6},
        ("TE9", "TE11"): {"km": 1.2},
        ("TE11", "TE12"): {"km": 1.4},
        ("TE12", "TE13"): {"km": 0.8},

        ("CC22", "CC21"): {"km": 1.2},
        ("CC21", "CC20"): {"km": 1.0},
        ("CC20", "CC19"): {"km": 0.8},
        ("CC19", "CC17"): {"km": 2.2},
    }

    # ==== TASK 1 – BUILD GRAPH ====
    G = nx.Graph()
    for (s1, s2), v in manual_distances.items():
        G.add_edge(
            s1,
            s2,
            km=v["km"],
            mile=v["km"] * 0.621371
        )

    # ==== TASK 1 - CREATE GRAPH ==== 
    fig, ax = plt.subplots(figsize=(20, 25))
    ax.set_xlim(0, 45)
    ax.set_ylim(10, 45)
    ax.axis("off")
    ax.set_aspect("equal", adjustable="box")

    pos = {
        row["station_code"]: (row["x"], row["y"])
        for _, row in df.iterrows()
    }

    line_colors = {
        "NSL": "red",
        "EWL": "mediumseagreen",
        "CCL": "orange",
        "TEL": "peru",
        "DTL": "blue"
    }

    # ==== TASK 1 - DRAW EDGE FROM GRAPH ====

    for u, v, data in G.edges(data=True):
        if u not in pos or v not in pos:
            continue

        x1, y1 = pos[u]
        x2, y2 = pos[v]

        line_name = station_line_map.get(u)
        color = line_colors.get(line_name, "black")

        ax.plot(
            [x1, x2],
            [y1, y2],
            color=color,
            linewidth=4,
            label=line_name,
            zorder=1
        )

    df["x"] = pd.to_numeric(df["x"], errors="coerce")
    df["y"] = pd.to_numeric(df["y"], errors="coerce")
    df["is_interchange"] = pd.to_numeric(df["is_interchange"], errors="coerce").fillna(0).astype(int)

    # ==== TASK 1 - CHANGE MILE OR KM ====
    def draw_manual_distance_labels(ax, line_df, distance_dict):
        for i in range(len(line_df) - 1):
            s1 = line_df.iloc[i]["station_code"]
            s2 = line_df.iloc[i + 1]["station_code"]

            # lấy tọa độ 2 station
            x1 = line_df.iloc[i]["x"]
            y1 = line_df.iloc[i]["y"]
            x2 = line_df.iloc[i + 1]["x"]
            y2 = line_df.iloc[i + 1]["y"]

            # tìm khoảng cách trong dictionary
            if (s1, s2) in distance_dict:
                dist_km = distance_dict[(s1, s2)] ["km"]
            elif (s2, s1) in distance_dict:
                dist_km = distance_dict[(s2, s1)] ["km"]    
            else:
                continue
            if unit == "mile":
                dist = dist_km * 0.621371
                
            else:
                dist = dist_km

            label = f"{dist:.3f}".rstrip("0").rstrip(".") + f" {unit}"

            # trung điểm
            mid_x = (x1 + x2) / 2
            mid_y = (y1 + y2) / 2

            # offset để chữ không đè line
            dx = x2 - x1
            dy = y2 - y1

            if dx == 0:          # line dọc
                off_x, off_y = 0.8, 0
            elif dy == 0:        # line ngang
                off_x, off_y = 0, 1
            else:                # line chéo
                off_x, off_y = 0.8, 0.8

            ax.text(
                mid_x + off_x,
                mid_y + off_y,
                # f"{dist:.1f} {unit} ",
                label,
                fontsize=10,
                fontweight="bold",
                ha="center",
                va="center",
                bbox=dict(facecolor="white", edgecolor="gray", alpha=0.85, pad=0.4),
                zorder=6
            )
    text_cols = ["station_code", "station_name", "line"]
    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
    # ==== TASK 1 CHOOSE STATIONS TO DRAW ====

    stations_to_draw = [
        "EW25", "EW24", "EW23", "EW22", "EW21",
        "NS1", "NS2", "NS3", "NS4", "NS5",
        "DT8", "DT9", "DT10", "DT11", "DT12",
        "TE8", "TE9", "TE11", "TE12", "TE13",
        "CC22", "CC21","CC20", "CC19", "CC17"
    ]
    plot_df = df[df["station_code"].isin(stations_to_draw)].copy()

    # ==== TASK 1 - ARRANGE STATIONS IN ORDER ====
    ew_order = ["EW25", "EW24", "EW23", "EW22", "EW21"]
    ns_order = ["NS1", "NS2", "NS3", "NS4", "NS5"]
    dt_order = ["DT8", "DT9", "DT10", "DT11", "DT12"]
    te_order = ["TE8", "TE9", "TE11", "TE12", "TE13"]
    cc_order = ["CC22", "CC21","CC20", "CC19", "CC17"]

    ns_df = plot_df[plot_df["station_code"].isin(ns_order)].copy()
    ew_df = plot_df[plot_df["station_code"].isin(ew_order)].copy()
    cc_df = plot_df[plot_df["station_code"].isin(cc_order)].copy()
    te_df = plot_df[plot_df["station_code"].isin(te_order)].copy()
    dt_df = plot_df[plot_df["station_code"].isin(dt_order)].copy()

    ns_df["station_code"] = pd.Categorical(ns_df["station_code"], categories=ns_order, ordered=True)
    ns_df = ns_df.sort_values("station_code")

    ew_df["station_code"] = pd.Categorical(ew_df["station_code"], categories=ew_order, ordered=True)
    ew_df = ew_df.sort_values("station_code")

    cc_df["station_code"] = pd.Categorical(cc_df["station_code"], categories=cc_order, ordered=True)
    cc_df = cc_df.sort_values("station_code")

    te_df["station_code"] = pd.Categorical(te_df["station_code"], categories=te_order, ordered=True)
    te_df = te_df.sort_values("station_code")

    dt_df["station_code"] = pd.Categorical(dt_df["station_code"], categories=dt_order, ordered=True)
    dt_df = dt_df.sort_values("station_code")

    # ==== TASK 1 - DRAW DISTANCE LABELS ====

    draw_manual_distance_labels(ax, ns_df, manual_distances)
    draw_manual_distance_labels(ax, ew_df, manual_distances)
    draw_manual_distance_labels(ax, cc_df, manual_distances)
    draw_manual_distance_labels(ax, te_df, manual_distances)
    draw_manual_distance_labels(ax, dt_df, manual_distances)

    # ==== TASK 1 - DRAW NORMAL STATIONS ====
    line_colors = {
        "NSL": "red",
        "EWL": "mediumseagreen",
        "CCL": "orange",
        "TEL": "peru",
        "DTL": "blue"
    }
    # ==== TASK 1 - NORMAL STATIONS AND INTERCHANGE STATIONS ====
    normal_df = plot_df[plot_df["is_interchange"] == 0].copy()
    inter_df = plot_df[plot_df["is_interchange"] == 1].copy()
    

    for line_name, color in line_colors.items():
        temp_df = normal_df[normal_df["line"] == line_name]

        if not temp_df.empty:
            ax.scatter(
                temp_df["x"], temp_df["y"],
                s=120,
                color=color,
                edgecolors="black",
                linewidths=1.5,
                zorder=3,
                label=line_name
            )
    # ==== TASK 1 - DRAW INTERCHANGE STATIONS ====
    if not inter_df.empty:
        ax.scatter(
            inter_df["x"], inter_df["y"],
            s=220,
            color="lightgray",
            edgecolors="black",
            linewidths=2,
            zorder=4
        )

    # ==== TASK 1 - LABEL OFFSET ====
    label_offsets = {
        "EW25": (-0.5, -1),
        "EW24": (0.5, -1),
        "EW23": (-1.5, -1),
        "EW22": (-1, -1),
        "EW21": (-1, -1),

        "NS2": (-5.95, -0.5),
        "NS3": (-5.95, -0.25),
        "NS4": (-6.25, -0.25),
        "NS5": (-5.25, -0.25),

        "DT8": (-5.5, 0.5),
        "DT9": (-5, 2),
        "DT10": (1.25, 0.25),
        "DT11": (1, 0.5),
        "DT12": (0.75, -0.5),

        "TE8": (0.75, -0.5),
        "TE9": (0.75, -0.5),
        "TE12": (0.75, -0.5),
        "TE13": (-0.75, -1.25),

        "CC21": (-5.95, 0.25),
        "CC20": (-5, 0.25),

    }
    # dx > 0 → sang phải
    # dx < 0 → sang trái
    # dy > 0 → lên trên
    # dy < 0 → xuống dưới

    # ==== STATION LABELS ====
    for _, row in plot_df.iterrows():
        code = row["station_code"]
        if code not in label_offsets:
            continue

        dx, dy = label_offsets[code]

        ax.text(
            row["x"] + dx,
            row["y"] + dy,
            row["station_name"],
            fontsize=15,
            fontweight="bold",
            zorder=5
        )

    # ==== TASK 2 – CALCULATE STATISTICS =====
    total_km = sum(data["km"] for _, _, data in G.edges(data=True))
    total_mile = sum(data["mile"] for _, _, data in G.edges(data=True))

    avg_km = np.mean([data["km"] for _, _, data in G.edges(data=True)])
    avg_mile = np.mean([data["mile"] for _, _, data in G.edges(data=True)])

    print("Total km:", total_km)
    print("Total mile:", total_mile)
    print("Avg km:", avg_km)
    print("Avg mile:", avg_mile)

    # bật legend 
    legend = ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.05),
        ncol=5, 
        fontsize=12,
        frameon=True,
        fancybox=True,
        shadow=False,   
        borderpad=1,
        labelspacing=1,
        handlelength=2,
        handletextpad=0.6,
    )
    legend.get_frame().set_alpha(0.9)

    ax.set_title("MRT Network Map", fontsize=20)
    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    plt.savefig("static/map.png")
    plt.close()

    # return render_template("index.html",
    #     total_km=round(total_km, 2),
    #     total_mile=round(total_mile, 2),
    #     avg_km=round(avg_km, 2),
    #     avg_mile=round(avg_mile, 2)
    # )
    if unit == "mile":
        total = total_mile
        avg = avg_mile
    else:
        total = total_km
        avg = avg_km

    return render_template(
        "index.html",
        total=round(total, 2),
        avg=round(avg, 2),
        unit=unit
    )

if __name__ == "__main__":
    app.run(debug=True)