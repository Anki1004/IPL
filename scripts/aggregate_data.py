"""
IPL BI Dashboard — Data Aggregator
Builds the complete data.json for the multi-page interactive dashboard.
"""

import pandas as pd
import json

INPUT = "/mnt/user-data/outputs/IPL_cleaned.csv"
OUTPUT = "/home/claude/dashboard_full_data.json"

print("📂 Loading cleaned data...")
df = pd.read_csv(INPUT, low_memory=False)
df["date"] = pd.to_datetime(df["date"])

match_df = df.drop_duplicates(subset=["match_id"])[
    ["match_id", "year", "season", "venue", "city", "toss_winner",
     "toss_decision", "match_won_by", "win_outcome", "player_of_match"]
].copy()

# Team brand colors and short codes
TEAM_META = {
    "Chennai Super Kings": ("CSK", "#FFFF3C"),
    "Mumbai Indians": ("MI", "#004BA0"),
    "Royal Challengers Bengaluru": ("RCB", "#EC1C24"),
    "Kolkata Knight Riders": ("KKR", "#3A225D"),
    "Delhi Capitals": ("DC", "#17479E"),
    "Punjab Kings": ("PBKS", "#DD1F2D"),
    "Rajasthan Royals": ("RR", "#EA1A85"),
    "Sunrisers Hyderabad": ("SRH", "#FF822A"),
    "Gujarat Titans": ("GT", "#1B2133"),
    "Lucknow Super Giants": ("LSG", "#3496FE"),
    "Deccan Chargers": ("DCH", "#2C3E94"),
    "Pune Warriors": ("PW", "#4B0082"),
    "Gujarat Lions": ("GL", "#E04F16"),
    "Rising Pune Supergiants": ("RPS", "#B9006E"),
    "Kochi Tuskers Kerala": ("KTK", "#800080"),
}

print("🧮 Aggregating overview & seasons...")

# ============== SEASONS ==============
seasons = {}
for year in sorted(df["year"].unique()):
    y_match = match_df[match_df["year"] == year]
    y_df = df[df["year"] == year]

    first_inn = y_df[y_df["innings"] == 1].groupby("match_id")["runs_total"].sum()
    avg_score = round(first_inn.mean(), 1) if len(first_inn) else 0

    sixes = int((y_df["runs_batter"] == 6).sum())
    fours = int((y_df["runs_batter"] == 4).sum())

    # Champion = winner of latest match in that year
    last_match = y_match.sort_values("match_id", ascending=False).iloc[0] if len(y_match) else None

    # Top scorer & top wicket-taker that year
    yr_top_runs = y_df.groupby("batter")["runs_batter"].sum().sort_values(ascending=False).head(1)
    yr_top_wkts_df = y_df[y_df["wicket_kind"].notna() & (y_df["wicket_kind"] != "run out")]
    yr_top_wkts = yr_top_wkts_df.groupby("bowler").size().sort_values(ascending=False).head(1)

    seasons[int(year)] = {
        "matches": int(len(y_match)),
        "avg_score": avg_score,
        "sixes": sixes,
        "fours": fours,
        "total_runs": int(y_df["runs_total"].sum()),
        "wickets": int(len(yr_top_wkts_df)),
        "orange_cap": {"player": yr_top_runs.index[0], "runs": int(yr_top_runs.iloc[0])} if len(yr_top_runs) else None,
        "purple_cap": {"player": yr_top_wkts.index[0], "wickets": int(yr_top_wkts.iloc[0])} if len(yr_top_wkts) else None,
    }

# ============== ALL-TIME OVERVIEW ==============
total_matches = int(len(match_df))
total_balls = int(len(df))
total_runs = int(df["runs_total"].sum())
total_sixes = int((df["runs_batter"] == 6).sum())
total_fours = int((df["runs_batter"] == 4).sum())
total_wickets_df = df[df["wicket_kind"].notna() & (df["wicket_kind"] != "run out")]
total_wickets = int(len(total_wickets_df))

# All-time avg score
all_first_inn = df[df["innings"] == 1].groupby("match_id")["runs_total"].sum()

# Toss
toss_winner_won = (match_df["toss_winner"] == match_df["match_won_by"]).sum()
toss_pct = round(toss_winner_won / len(match_df) * 100, 1)
bat_first = match_df[match_df["toss_decision"] == "bat"]
field_first = match_df[match_df["toss_decision"] == "field"]
bat_first_win = round((bat_first["toss_winner"] == bat_first["match_won_by"]).mean() * 100, 1)
field_first_win = round((field_first["toss_winner"] == field_first["match_won_by"]).mean() * 100, 1)

# All-time team stats
all_teams_played = df.drop_duplicates(["match_id", "innings"])[["match_id", "batting_team"]].drop_duplicates(["match_id", "batting_team"])
team_played_dict = all_teams_played["batting_team"].value_counts().to_dict()
team_won_dict = match_df["match_won_by"].value_counts().to_dict()

print("🧮 Aggregating per-team data...")

# ============== PER-TEAM ==============
teams = {}
all_team_names = list(set(team_played_dict.keys()))
for team in all_team_names:
    if team not in TEAM_META:
        continue
    short, color = TEAM_META[team]
    played = team_played_dict.get(team, 0)
    won = team_won_dict.get(team, 0)
    if played < 20:  # skip super-marginal teams
        continue

    # Per-year wins
    team_year_played = all_teams_played[all_teams_played["batting_team"] == team]
    team_year_played = team_year_played.merge(
        match_df[["match_id", "year"]], on="match_id"
    )
    by_year_played = team_year_played["year"].value_counts().sort_index().to_dict()
    team_won_matches = match_df[match_df["match_won_by"] == team]
    by_year_won = team_won_matches["year"].value_counts().sort_index().to_dict()
    yearly = []
    for yr in sorted(by_year_played.keys()):
        yearly.append({
            "year": int(yr),
            "played": int(by_year_played[yr]),
            "won": int(by_year_won.get(yr, 0))
        })

    # Top batters when batting for this team
    team_batting = df[df["batting_team"] == team]
    top_b = team_batting.groupby("batter").agg(
        runs=("runs_batter", "sum"),
        balls=("valid_ball", "sum")
    ).reset_index()
    top_b["sr"] = (top_b["runs"] / top_b["balls"] * 100).round(1)
    top_b = top_b.sort_values("runs", ascending=False).head(5)
    top_batters = [{"name": r.batter, "runs": int(r.runs), "sr": float(r.sr)}
                   for r in top_b.itertuples()]

    # Top bowlers (when bowling for this team)
    team_bowling = df[df["bowling_team"] == team]
    team_wickets_df = team_bowling[team_bowling["wicket_kind"].notna() & (team_bowling["wicket_kind"] != "run out")]
    top_bw = team_wickets_df.groupby("bowler").size().reset_index(name="wickets")
    bowler_econ = team_bowling.groupby("bowler").agg(
        runs_bowled=("runs_bowler", "sum"),
        valid=("valid_ball", "sum")
    ).reset_index()
    bowler_econ["economy"] = (bowler_econ["runs_bowled"] * 6 / bowler_econ["valid"]).round(2)
    top_bw = top_bw.merge(bowler_econ[["bowler", "economy"]], on="bowler", how="left")
    top_bw = top_bw.sort_values("wickets", ascending=False).head(5)
    top_bowlers = [{"name": r.bowler, "wickets": int(r.wickets), "economy": float(r.economy)}
                   for r in top_bw.itertuples()]

    # Head-to-head (top 5 opponents)
    h2h = match_df[(match_df["match_won_by"] == team)]
    h2h_won = {}
    h2h_lost = {}
    for _, row in match_df.iterrows():
        if team not in [row["toss_winner"], row["match_won_by"]]:
            continue
    # Better h2h: get opponents from batting/bowling team relationship
    team_matches = df[(df["batting_team"] == team) | (df["bowling_team"] == team)].drop_duplicates("match_id")
    h2h_records = {}
    for _, m in team_matches.iterrows():
        opponent = m["bowling_team"] if m["batting_team"] == team else m["batting_team"]
        if opponent not in h2h_records:
            h2h_records[opponent] = {"played": 0, "won": 0}
        h2h_records[opponent]["played"] += 1
        if m["match_won_by"] == team:
            h2h_records[opponent]["won"] += 1
    h2h_list = []
    for opp, rec in h2h_records.items():
        if opp in TEAM_META and rec["played"] >= 5:
            h2h_list.append({
                "team": opp,
                "short": TEAM_META[opp][0],
                "color": TEAM_META[opp][1],
                "played": rec["played"],
                "won": rec["won"],
                "win_pct": round(rec["won"]/rec["played"]*100, 1)
            })
    h2h_list.sort(key=lambda x: x["played"], reverse=True)

    teams[short] = {
        "name": team,
        "short": short,
        "color": color,
        "played": int(played),
        "won": int(won),
        "win_pct": round(won/played*100, 1),
        "yearly": yearly,
        "top_batters": top_batters,
        "top_bowlers": top_bowlers,
        "h2h": h2h_list[:8]
    }

print(f"   ✅ {len(teams)} teams aggregated")

print("🧮 Aggregating per-player data (top 30 batters + top 30 bowlers)...")

# ============== PER-PLAYER (top 30 batters) ==============
all_batters = df.groupby("batter").agg(
    runs=("runs_batter", "sum"),
    balls=("valid_ball", "sum")
).reset_index()
all_batters["sr"] = (all_batters["runs"] / all_batters["balls"] * 100).round(1)
all_batters = all_batters.sort_values("runs", ascending=False)

# Take top 30
top_batters_global = all_batters.head(30)
batters_data = {}
for _, row in top_batters_global.iterrows():
    name = row["batter"]
    pdf = df[df["batter"] == name]

    # Year-by-year
    yearly = pdf.groupby("year").agg(
        runs=("runs_batter", "sum"),
        balls=("valid_ball", "sum")
    ).reset_index()
    yearly["sr"] = (yearly["runs"] / yearly["balls"] * 100).round(1)
    yearly_list = [{"year": int(r.year), "runs": int(r.runs), "sr": float(r.sr)}
                   for r in yearly.itertuples()]

    # Teams played for
    teams_for = pdf["batting_team"].unique().tolist()
    teams_for_short = [TEAM_META[t][0] for t in teams_for if t in TEAM_META]

    # Sixes / fours
    sixes = int((pdf["runs_batter"] == 6).sum())
    fours = int((pdf["runs_batter"] == 4).sum())

    # Best season (most runs)
    best_season = yearly.loc[yearly["runs"].idxmax()] if len(yearly) else None

    batters_data[name] = {
        "name": name,
        "type": "batter",
        "runs": int(row["runs"]),
        "balls": int(row["balls"]),
        "sr": float(row["sr"]),
        "sixes": sixes,
        "fours": fours,
        "yearly": yearly_list,
        "teams": teams_for_short,
        "best_season": {"year": int(best_season["year"]), "runs": int(best_season["runs"])} if best_season is not None else None
    }

print(f"   ✅ {len(batters_data)} batters profiled")

# ============== PER-PLAYER (top 30 bowlers) ==============
wickets_df = df[df["wicket_kind"].notna() & (df["wicket_kind"] != "run out")]
all_bowlers = wickets_df.groupby("bowler").size().reset_index(name="wickets")
bowler_econ_all = df.groupby("bowler").agg(
    runs_bowled=("runs_bowler", "sum"),
    valid=("valid_ball", "sum")
).reset_index()
bowler_econ_all["economy"] = (bowler_econ_all["runs_bowled"] * 6 / bowler_econ_all["valid"]).round(2)
all_bowlers = all_bowlers.merge(bowler_econ_all, on="bowler", how="left")
all_bowlers = all_bowlers.sort_values("wickets", ascending=False)

top_bowlers_global = all_bowlers.head(30)
bowlers_data = {}
for _, row in top_bowlers_global.iterrows():
    name = row["bowler"]

    # Year-by-year
    pdf_bowl = df[df["bowler"] == name]
    pdf_wkt = wickets_df[wickets_df["bowler"] == name]

    yearly_w = pdf_wkt.groupby("year").size().reset_index(name="wickets")
    yearly_e = pdf_bowl.groupby("year").agg(
        runs_bowled=("runs_bowler", "sum"),
        valid=("valid_ball", "sum")
    ).reset_index()
    yearly_e["economy"] = (yearly_e["runs_bowled"] * 6 / yearly_e["valid"]).round(2)
    yearly_merged = yearly_e.merge(yearly_w, on="year", how="left").fillna({"wickets": 0})
    yearly_list = [{"year": int(r.year), "wickets": int(r.wickets), "economy": float(r.economy)}
                   for r in yearly_merged.itertuples()]

    teams_for = pdf_bowl["bowling_team"].unique().tolist()
    teams_for_short = [TEAM_META[t][0] for t in teams_for if t in TEAM_META]

    best = yearly_merged.loc[yearly_merged["wickets"].idxmax()] if len(yearly_merged) else None

    bowlers_data[name] = {
        "name": name,
        "type": "bowler",
        "wickets": int(row["wickets"]),
        "balls": int(row["valid"]),
        "economy": float(row["economy"]),
        "runs_conceded": int(row["runs_bowled"]),
        "yearly": yearly_list,
        "teams": teams_for_short,
        "best_season": {"year": int(best["year"]), "wickets": int(best["wickets"])} if best is not None else None
    }

print(f"   ✅ {len(bowlers_data)} bowlers profiled")

print("🧮 Aggregating per-venue data...")

# ============== PER-VENUE ==============
venues = {}
for venue in match_df["venue"].value_counts().head(20).index:
    v_match = match_df[match_df["venue"] == venue]
    v_df = df[df["venue"] == venue]

    if len(v_match) < 10:
        continue

    # First innings avg score
    v_first = v_df[v_df["innings"] == 1].groupby("match_id")["runs_total"].sum()
    v_avg = round(v_first.mean(), 1)

    # Toss decision distribution
    toss_decisions = v_match["toss_decision"].value_counts(normalize=True)
    field_pct = round(toss_decisions.get("field", 0) * 100, 1)

    # Bat first vs field first win %
    v_bat = v_match[v_match["toss_decision"] == "bat"]
    v_field = v_match[v_match["toss_decision"] == "field"]
    v_bat_win = round((v_bat["toss_winner"] == v_bat["match_won_by"]).mean() * 100, 1) if len(v_bat) else 0
    v_field_win = round((v_field["toss_winner"] == v_field["match_won_by"]).mean() * 100, 1) if len(v_field) else 0

    # Highest team total at venue
    venue_innings = v_df.groupby(["match_id", "innings", "batting_team"])["runs_total"].sum().reset_index()
    highest = venue_innings.sort_values("runs_total", ascending=False).head(3)
    top_totals = [{"team": TEAM_META.get(r.batting_team, (r.batting_team, "#888"))[0],
                   "runs": int(r.runs_total)} for r in highest.itertuples()]

    # First match year, latest year
    venue_years = v_match["year"]

    venues[venue] = {
        "name": venue,
        "matches": int(len(v_match)),
        "avg_first_innings": v_avg,
        "field_first_pct": field_pct,
        "bat_first_pct": round(100 - field_pct, 1),
        "bat_first_win_pct": v_bat_win,
        "field_first_win_pct": v_field_win,
        "first_year": int(venue_years.min()),
        "latest_year": int(venue_years.max()),
        "top_totals": top_totals,
        "city": v_match["city"].mode().iloc[0] if len(v_match) else ""
    }

print(f"   ✅ {len(venues)} venues profiled")

# ============== SEASON TOP PLAYERS ==============
print("🧮 Aggregating top players per season (for season filter)...")
season_top = {}
for year in sorted(df["year"].unique()):
    y_df = df[df["year"] == year]
    # Top 5 batters
    yb = y_df.groupby("batter")["runs_batter"].sum().sort_values(ascending=False).head(5)
    # Top 5 bowlers
    y_wkt = y_df[y_df["wicket_kind"].notna() & (y_df["wicket_kind"] != "run out")]
    ybw = y_wkt.groupby("bowler").size().sort_values(ascending=False).head(5)
    # Team standings (within that year)
    y_match = match_df[match_df["year"] == year]
    y_played = y_df.drop_duplicates(["match_id", "innings"])[["match_id", "batting_team"]].drop_duplicates(["match_id", "batting_team"])
    y_pld = y_played["batting_team"].value_counts().to_dict()
    y_won = y_match["match_won_by"].value_counts().to_dict()
    y_standings = []
    for t, p in y_pld.items():
        if t in TEAM_META:
            w = y_won.get(t, 0)
            y_standings.append({"team": t, "short": TEAM_META[t][0], "color": TEAM_META[t][1],
                                "played": p, "won": w, "win_pct": round(w/p*100, 1)})
    y_standings.sort(key=lambda x: x["win_pct"], reverse=True)

    season_top[int(year)] = {
        "top_batters": [{"name": n, "runs": int(r)} for n, r in yb.items()],
        "top_bowlers": [{"name": n, "wickets": int(w)} for n, w in ybw.items()],
        "standings": y_standings,
    }

# ============== ASSEMBLE ==============
out = {
    "kpi_alltime": {
        "matches": total_matches,
        "balls": total_balls,
        "runs": total_runs,
        "sixes": total_sixes,
        "fours": total_fours,
        "wickets": total_wickets,
    },
    "toss": {
        "winner_won_pct": toss_pct,
        "bat_first_win_pct": bat_first_win,
        "field_first_win_pct": field_first_win,
        "field_decisions_pct": round(len(field_first)/len(match_df)*100, 1),
    },
    "seasons": seasons,            # year -> { matches, avg_score, sixes, fours, ...}
    "season_detail": season_top,   # year -> { top_batters, top_bowlers, standings }
    "teams": teams,                # short -> team detail
    "batters": batters_data,       # name -> batter profile
    "bowlers": bowlers_data,       # name -> bowler profile
    "venues": venues,              # venue name -> venue profile
}

with open(OUTPUT, "w") as f:
    json.dump(out, f, separators=(",", ":"), default=str)

import os
size_kb = os.path.getsize(OUTPUT) / 1024
print(f"\n💾 Saved → {OUTPUT}")
print(f"   File size: {size_kb:.1f} KB")
print(f"\n✅ Aggregation complete:")
print(f"   • {len(seasons)} seasons")
print(f"   • {len(teams)} teams (full profiles)")
print(f"   • {len(batters_data)} batters (full profiles)")
print(f"   • {len(bowlers_data)} bowlers (full profiles)")
print(f"   • {len(venues)} venues (full profiles)")
