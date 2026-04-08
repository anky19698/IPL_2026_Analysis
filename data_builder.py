"""
IPL Data Builder
Constructs all analytics from CricSheet ball-by-ball data:
  - Head-to-head records
  - Venue statistics
  - Batter vs bowler matchups
  - Player career stats & milestones
  - Match results & winners
"""

import pandas as pd
import numpy as np
import streamlit as st
from cricsheet_fetcher import load_deliveries, load_match_info, CACHE_TTL_SECONDS

# ─── Team name normalisation ─────────────────────────────────────────────────
# CricSheet uses full names; map them to short codes used in the app.

TEAM_CODE_MAP = {
    "Chennai Super Kings": "CSK",
    "Mumbai Indians": "MI",
    "Royal Challengers Bangalore": "RCB",
    "Royal Challengers Bengaluru": "RCB",
    "Kolkata Knight Riders": "KKR",
    "Sunrisers Hyderabad": "SRH",
    "Delhi Capitals": "DC",
    "Delhi Daredevils": "DC",
    "Punjab Kings": "PBKS",
    "Kings XI Punjab": "PBKS",
    "Rajasthan Royals": "RR",
    "Lucknow Super Giants": "LSG",
    "Gujarat Titans": "GT",
    "Rising Pune Supergiant": "RPS",
    "Rising Pune Supergiants": "RPS",
    "Pune Warriors": "PW",
    "Gujarat Lions": "GL",
    "Deccan Chargers": "SRH",
    "Kochi Tuskers Kerala": "KTK",
}

CURRENT_TEAMS = {"CSK", "MI", "RCB", "KKR", "SRH", "DC", "PBKS", "RR", "LSG", "GT"}


def _code(team_name: str) -> str:
    return TEAM_CODE_MAP.get(team_name, team_name)


# ─── Head-to-Head ─────────────────────────────────────────────────────────────

@st.cache_data(ttl=CACHE_TTL_SECONDS, show_spinner=False)
def build_head_to_head() -> dict:
    """
    Build all-time head-to-head records from match results.
    Returns dict keyed by frozenset({team1_code, team2_code}).
    """
    info_df = load_match_info()

    # Extract winner for each match
    winners = info_df[info_df["field"] == "winner"][["match_id", "value"]].copy()
    winners.columns = ["match_id", "winner"]

    # Extract teams for each match
    teams = info_df[info_df["field"] == "team"][["match_id", "value"]].copy()
    teams.columns = ["match_id", "team"]
    match_teams = teams.groupby("match_id")["team"].apply(list).reset_index()
    match_teams = match_teams[match_teams["team"].apply(len) == 2]

    # Extract no-result / draw
    outcomes = info_df[info_df["field"] == "outcome"][["match_id", "value"]].copy()
    outcomes.columns = ["match_id", "outcome"]

    merged = match_teams.merge(winners, on="match_id", how="left")
    merged = merged.merge(outcomes, on="match_id", how="left")

    h2h = {}
    for _, row in merged.iterrows():
        t1_full, t2_full = row["team"][0], row["team"][1]
        t1, t2 = _code(t1_full), _code(t2_full)
        if t1 not in CURRENT_TEAMS or t2 not in CURRENT_TEAMS:
            continue

        key = tuple(sorted([t1, t2]))
        if key not in h2h:
            h2h[key] = {"team1": key[0], "team2": key[1],
                        "team1_wins": 0, "team2_wins": 0,
                        "no_result": 0, "total": 0}

        h2h[key]["total"] += 1
        winner = row.get("winner")
        if pd.notna(winner):
            w_code = _code(winner)
            if w_code == key[0]:
                h2h[key]["team1_wins"] += 1
            elif w_code == key[1]:
                h2h[key]["team2_wins"] += 1
        else:
            h2h[key]["no_result"] += 1

    return h2h


def get_h2h(team_a: str, team_b: str) -> dict:
    """Return head-to-head record for two team codes."""
    h2h = build_head_to_head()
    key = tuple(sorted([team_a, team_b]))
    rec = h2h.get(key)
    if rec is None:
        return {"team1": team_a, "team2": team_b,
                "team1_wins": 0, "team2_wins": 0, "total": 0}
    if rec["team1"] == team_a:
        return {"team1": team_a, "team2": team_b,
                "team1_wins": rec["team1_wins"],
                "team2_wins": rec["team2_wins"],
                "total": rec["total"]}
    else:
        return {"team1": team_a, "team2": team_b,
                "team1_wins": rec["team2_wins"],
                "team2_wins": rec["team1_wins"],
                "total": rec["total"]}


@st.cache_data(ttl=CACHE_TTL_SECONDS, show_spinner=False)
def get_h2h_match_results(team_a: str, team_b: str) -> list[dict]:
    """
    Return detailed match-by-match results between two teams.
    Each entry has: date, season, venue, winner, margin (runs/wickets), result_text.
    Sorted newest first.
    """
    info_df = load_match_info()

    # All team name variants that map to our codes
    a_names = {k for k, v in TEAM_CODE_MAP.items() if v == team_a}
    b_names = {k for k, v in TEAM_CODE_MAP.items() if v == team_b}

    # Build per-match teams list
    teams = info_df[info_df["field"] == "team"][["match_id", "value"]].copy()
    teams.columns = ["match_id", "team"]
    match_teams = teams.groupby("match_id")["team"].apply(set).reset_index()

    # Filter to matches involving both teams
    mask = match_teams["team"].apply(
        lambda s: bool(s & a_names) and bool(s & b_names)
    )
    relevant_ids = set(match_teams[mask]["match_id"].astype(str))

    if not relevant_ids:
        return []

    relevant_info = info_df[info_df["match_id"].astype(str).isin(relevant_ids)].copy()

    # Pivot fields per match
    def _extract(field):
        sub = relevant_info[relevant_info["field"] == field][["match_id", "value"]].copy()
        sub.columns = ["match_id", field]
        sub["match_id"] = sub["match_id"].astype(str)
        return sub

    winners = _extract("winner")
    winner_runs = _extract("winner_runs")
    winner_wickets = _extract("winner_wickets")
    dates = _extract("date")
    venues = _extract("venue")
    seasons = _extract("season")
    outcomes = _extract("outcome")

    base = pd.DataFrame({"match_id": list(relevant_ids)})
    for extra in [winners, winner_runs, winner_wickets, dates, venues, seasons, outcomes]:
        base = base.merge(extra, on="match_id", how="left")

    results = []
    for _, row in base.iterrows():
        winner_full = row.get("winner")
        w_code = _code(winner_full) if pd.notna(winner_full) else None

        margin = ""
        if pd.notna(row.get("winner_runs")):
            margin = f"by {int(float(row['winner_runs']))} runs"
        elif pd.notna(row.get("winner_wickets")):
            margin = f"by {int(float(row['winner_wickets']))} wickets"

        if w_code:
            result_text = f"{w_code} won {margin}"
        elif pd.notna(row.get("outcome")):
            result_text = str(row["outcome"]).capitalize()
        else:
            result_text = "No result"

        raw_date = str(row.get("date", ""))
        display_date = raw_date.replace("/", "-") if raw_date else ""

        results.append({
            "date": display_date,
            "season": str(row.get("season", "")),
            "venue": str(row.get("venue", "")),
            "winner": w_code or "",
            "margin": margin,
            "result_text": result_text,
        })

    results.sort(key=lambda r: r["date"], reverse=True)
    return results


# ─── Venue Statistics ─────────────────────────────────────────────────────────

VENUE_NORMALISE = {
    "m.chinnaswamy stadium": "M. Chinnaswamy Stadium, Bengaluru",
    "m chinnaswamy stadium": "M. Chinnaswamy Stadium, Bengaluru",
    "chinnaswamy": "M. Chinnaswamy Stadium, Bengaluru",
    "wankhede stadium": "Wankhede Stadium, Mumbai",
    "wankhede": "Wankhede Stadium, Mumbai",
    "ma chidambaram stadium, chepauk, chennai": "M.A. Chidambaram Stadium, Chennai",
    "ma chidambaram stadium, chepauk": "M.A. Chidambaram Stadium, Chennai",
    "chepauk": "M.A. Chidambaram Stadium, Chennai",
    "chidambaram": "M.A. Chidambaram Stadium, Chennai",
    "eden gardens": "Eden Gardens, Kolkata",
    "rajiv gandhi international stadium, uppal": "Rajiv Gandhi Intl. Stadium, Hyderabad",
    "rajiv gandhi international stadium": "Rajiv Gandhi Intl. Stadium, Hyderabad",
    "arun jaitley stadium, delhi": "Arun Jaitley Stadium, Delhi",
    "arun jaitley stadium": "Arun Jaitley Stadium, Delhi",
    "feroz shah kotla": "Arun Jaitley Stadium, Delhi",
    "narendra modi stadium, ahmedabad": "Narendra Modi Stadium, Ahmedabad",
    "narendra modi stadium": "Narendra Modi Stadium, Ahmedabad",
    "motera": "Narendra Modi Stadium, Ahmedabad",
    "sardar patel stadium, motera": "Narendra Modi Stadium, Ahmedabad",
    "bharat ratna shri atal bihari vajpayee ekana cricket stadium, lucknow": "Ekana Cricket Stadium, Lucknow",
    "ekana cricket stadium, lucknow": "Ekana Cricket Stadium, Lucknow",
    "ekana cricket stadium": "Ekana Cricket Stadium, Lucknow",
    "sawai mansingh stadium": "Sawai Mansingh Stadium, Jaipur",
    "punjab cricket association is bindra stadium, mohali": "PCA Stadium, Mohali",
    "punjab cricket association stadium, mohali": "PCA Stadium, Mohali",
    "maharaja yadavindra singh international cricket stadium, mullanpur": "New PCA Stadium, Mullanpur",
    "new pca stadium, mullanpur": "New PCA Stadium, Mullanpur",
    "himachal pradesh cricket association stadium": "HPCA Stadium, Dharamsala",
    "barsapara cricket stadium, guwahati": "ACA Stadium, Guwahati",
    "aca-vdca cricket stadium, guwahati": "ACA Stadium, Guwahati",
    "shaheed veer narayan singh international stadium": "SVN Stadium, Raipur",
    "dr. y.s. rajasekhara reddy aca-vdca cricket stadium, visakhapatnam": "ACA-VDCA Stadium, Visakhapatnam",
    "dr dy patil sports academy, navi mumbai": "DY Patil Stadium, Navi Mumbai",
    "brabourne stadium, mumbai": "Brabourne Stadium, Mumbai",
    "maharashtra cricket association stadium, pune": "MCA Stadium, Pune",
    "subrata roy sahara stadium": "MCA Stadium, Pune",
}


def _norm_venue(raw: str) -> str:
    if pd.isna(raw):
        return "Unknown"
    key = raw.strip().lower()
    for pattern, canonical in VENUE_NORMALISE.items():
        if pattern in key:
            return canonical
    return raw.strip()


@st.cache_data(ttl=CACHE_TTL_SECONDS, show_spinner=False)
def build_venue_stats() -> dict:
    """Build batting-first vs chasing win %, avg scores per venue."""
    df = load_deliveries()
    info_df = load_match_info()

    # Match-level aggregation: total runs per innings per match
    df["total_runs"] = df["runs_off_bat"].fillna(0) + df["extras"].fillna(0)
    innings_totals = (
        df.groupby(["match_id", "innings"])
        .agg(
            runs=("total_runs", "sum"),
            venue=("venue", "first"),
        )
        .reset_index()
    )
    innings_totals["venue_norm"] = innings_totals["venue"].apply(_norm_venue)

    # Avg first / second innings scores
    first_inn = innings_totals[innings_totals["innings"] == 1]
    second_inn = innings_totals[innings_totals["innings"] == 2]

    avg_first = first_inn.groupby("venue_norm")["runs"].mean()
    avg_second = second_inn.groupby("venue_norm")["runs"].mean()

    # Winners
    winners = info_df[info_df["field"] == "winner"][["match_id", "value"]].copy()
    winners.columns = ["match_id", "winner"]
    winners["match_id"] = winners["match_id"].astype(str)

    # Toss decision
    toss_dec = info_df[info_df["field"] == "toss_decision"][["match_id", "value"]].copy()
    toss_dec.columns = ["match_id", "toss_decision"]
    toss_dec["match_id"] = toss_dec["match_id"].astype(str)

    # Toss winner
    toss_win = info_df[info_df["field"] == "toss_winner"][["match_id", "value"]].copy()
    toss_win.columns = ["match_id", "toss_winner"]
    toss_win["match_id"] = toss_win["match_id"].astype(str)

    # Teams per match
    teams = info_df[info_df["field"] == "team"][["match_id", "value"]].copy()
    teams.columns = ["match_id", "team"]
    teams["match_id"] = teams["match_id"].astype(str)
    match_teams = teams.groupby("match_id")["team"].apply(list).reset_index()
    match_teams = match_teams[match_teams["team"].apply(len) == 2]

    # First batting team: toss winner bats → toss_winner is batting first
    # toss winner fields → other team is batting first
    match_meta = match_teams.merge(toss_win, on="match_id", how="left")
    match_meta = match_meta.merge(toss_dec, on="match_id", how="left")
    match_meta = match_meta.merge(winners, on="match_id", how="left")

    # Get venue from deliveries (first row per match)
    match_venue = df.drop_duplicates("match_id")[["match_id", "venue"]].copy()
    match_venue["match_id"] = match_venue["match_id"].astype(str)
    match_venue["venue_norm"] = match_venue["venue"].apply(_norm_venue)
    match_meta = match_meta.merge(match_venue[["match_id", "venue_norm"]], on="match_id", how="left")

    def _bat_first_team(row):
        teams_list = row["team"]
        tw = row.get("toss_winner")
        td = row.get("toss_decision")
        if pd.isna(tw) or pd.isna(td):
            return teams_list[0] if teams_list else None
        if td == "bat":
            return tw
        else:
            return [t for t in teams_list if t != tw][0] if len(teams_list) == 2 else teams_list[0]

    match_meta["bat_first"] = match_meta.apply(_bat_first_team, axis=1)

    venue_results = {}
    for _, row in match_meta.iterrows():
        v = row.get("venue_norm")
        if pd.isna(v) or v == "Unknown":
            continue
        winner = row.get("winner")
        bat_first = row.get("bat_first")
        if pd.isna(winner) or pd.isna(bat_first):
            continue

        if v not in venue_results:
            venue_results[v] = {"matches": 0, "bat_first_wins": 0, "bat_second_wins": 0}
        venue_results[v]["matches"] += 1
        if winner == bat_first:
            venue_results[v]["bat_first_wins"] += 1
        else:
            venue_results[v]["bat_second_wins"] += 1

    # Merge with avg scores
    venues = {}
    for v, rec in venue_results.items():
        total = rec["matches"]
        bf_w = rec["bat_first_wins"]
        bs_w = rec["bat_second_wins"]
        bf_pct = round(bf_w / total * 100, 1) if total else 50.0
        bs_pct = round(bs_w / total * 100, 1) if total else 50.0
        avg_1 = int(round(avg_first.get(v, 165)))
        avg_2 = int(round(avg_second.get(v, 155)))

        if bf_pct > 53:
            nature = "Defend-Friendly"
        elif bs_pct > 53:
            nature = "Chase-Friendly"
        else:
            nature = "Balanced"

        venues[v] = {
            "matches": total,
            "bat_first_wins": bf_w,
            "bat_second_wins": bs_w,
            "bat_first_pct": bf_pct,
            "bat_second_pct": bs_pct,
            "avg_1st_innings": avg_1,
            "avg_2nd_innings": avg_2,
            "nature": nature,
        }

    return venues


# ─── Batter vs Bowler Matchups ────────────────────────────────────────────────

@st.cache_data(ttl=CACHE_TTL_SECONDS, show_spinner=False)
def build_batter_vs_bowler() -> pd.DataFrame:
    """
    Aggregate all batter-vs-bowler matchups from ball-by-ball data.
    Returns a DataFrame with columns:
        striker, bowler, batting_team, bowling_team,
        balls, runs, dismissals, dots, fours, sixes, sr, avg
    """
    df = load_deliveries()
    df["batting_team_code"] = df["batting_team"].map(_code)
    df["bowling_team_code"] = df["bowling_team"].map(_code)

    bowlers_wicket_types = {
        "bowled", "caught", "caught and bowled", "lbw", "stumped", "hit wicket"
    }
    df["is_bowler_wicket"] = df["wicket_type"].isin(bowlers_wicket_types).astype(int)
    df["is_dot"] = (df["runs_off_bat"] == 0).astype(int)
    df["is_four"] = (df["runs_off_bat"] == 4).astype(int)
    df["is_six"] = (df["runs_off_bat"] == 6).astype(int)
    # Wides don't count as balls faced
    df["is_legal_ball"] = df["wides"].isna().astype(int)

    agg = (
        df.groupby(["striker", "bowler", "batting_team_code", "bowling_team_code"])
        .agg(
            balls=("is_legal_ball", "sum"),
            runs=("runs_off_bat", "sum"),
            dismissals=("is_bowler_wicket", "sum"),
            dots=("is_dot", "sum"),
            fours=("is_four", "sum"),
            sixes=("is_six", "sum"),
        )
        .reset_index()
    )

    # Only keep matchups with at least 6 balls
    agg = agg[agg["balls"] >= 6].copy()
    agg["sr"] = (agg["runs"] / agg["balls"] * 100).round(1)
    agg["avg"] = agg.apply(
        lambda r: round(r["runs"] / r["dismissals"], 1) if r["dismissals"] > 0 else float("inf"),
        axis=1,
    )

    return agg


def get_matchups_for_teams(team1: str, team2: str, min_balls: int = 10, top_n: int = 8) -> list[dict]:
    """
    Return top batter-vs-bowler matchups between two teams.
    Picks batters from team1 facing bowlers from team2 and vice versa.
    Sorted by total balls faced (most relevant matchups first).
    """
    bvb = build_batter_vs_bowler()

    mask = (
        ((bvb["batting_team_code"] == team1) & (bvb["bowling_team_code"] == team2)) |
        ((bvb["batting_team_code"] == team2) & (bvb["bowling_team_code"] == team1))
    )
    relevant = bvb[mask & (bvb["balls"] >= min_balls)].copy()
    relevant = relevant.sort_values("balls", ascending=False).head(top_n)

    results = []
    for _, row in relevant.iterrows():
        results.append({
            "batter": row["striker"],
            "batter_team": row["batting_team_code"],
            "bowler": row["bowler"],
            "bowler_team": row["bowling_team_code"],
            "balls": int(row["balls"]),
            "runs": int(row["runs"]),
            "dismissals": int(row["dismissals"]),
            "dots": int(row["dots"]),
            "fours": int(row["fours"]),
            "sixes": int(row["sixes"]),
            "sr": float(row["sr"]),
            "avg": float(row["avg"]) if row["avg"] != float("inf") else 0,
        })
    return results


# ─── Squad-Filtered Matchups (2026 rosters) ──────────────────────────────────

@st.cache_data(ttl=CACHE_TTL_SECONDS, show_spinner=False)
def _build_bvb_by_players() -> pd.DataFrame:
    """Aggregate batter-vs-bowler across all teams (player-level, ignoring historical team).
    No minimum-balls filter here; callers apply their own thresholds."""
    df = load_deliveries()
    bowlers_wicket_types = {
        "bowled", "caught", "caught and bowled", "lbw", "stumped", "hit wicket"
    }
    df["is_bowler_wicket"] = df["wicket_type"].isin(bowlers_wicket_types).astype(int)
    df["is_dot"] = (df["runs_off_bat"] == 0).astype(int)
    df["is_four"] = (df["runs_off_bat"] == 4).astype(int)
    df["is_six"] = (df["runs_off_bat"] == 6).astype(int)
    df["is_legal_ball"] = df["wides"].isna().astype(int)

    agg = (
        df.groupby(["striker", "bowler"])
        .agg(
            balls=("is_legal_ball", "sum"),
            runs=("runs_off_bat", "sum"),
            dismissals=("is_bowler_wicket", "sum"),
            dots=("is_dot", "sum"),
            fours=("is_four", "sum"),
            sixes=("is_six", "sum"),
        )
        .reset_index()
    )
    agg = agg[agg["balls"] >= 1].copy()
    agg["sr"] = (agg["runs"] / agg["balls"] * 100).round(1)
    agg["avg"] = agg.apply(
        lambda r: round(r["runs"] / r["dismissals"], 1) if r["dismissals"] > 0 else float("inf"),
        axis=1,
    )
    return agg


def get_squad_matchups(team1: str, team2: str, min_balls: int = 3, top_n: int = 15) -> list[dict]:
    """
    Return batter-vs-bowler matchups filtered by the 2026 squads of the two teams.
    Uses all historical IPL data between those players regardless of which team
    they played for in the past.  Sorted by dismissals desc, then balls desc.
    """
    from data import get_squad_names

    bvb = _build_bvb_by_players()
    squad1 = get_squad_names(team1)
    squad2 = get_squad_names(team2)

    mask = (
        (bvb["striker"].isin(squad1) & bvb["bowler"].isin(squad2)) |
        (bvb["striker"].isin(squad2) & bvb["bowler"].isin(squad1))
    )
    relevant = bvb[mask & (bvb["balls"] >= min_balls)].copy()
    # Hide 0-dismissal matchups unless the batter scored 150+ runs
    relevant = relevant[(relevant["dismissals"] > 0) | (relevant["runs"] > 150)]
    relevant = relevant.sort_values(
        ["dismissals", "balls"], ascending=[False, False]
    ).head(top_n)

    results = []
    for _, row in relevant.iterrows():
        batter_team = team1 if row["striker"] in squad1 else team2
        bowler_team = team2 if row["bowler"] in squad2 else team1
        results.append({
            "batter": row["striker"],
            "batter_team": batter_team,
            "bowler": row["bowler"],
            "bowler_team": bowler_team,
            "balls": int(row["balls"]),
            "runs": int(row["runs"]),
            "dismissals": int(row["dismissals"]),
            "dots": int(row["dots"]),
            "fours": int(row["fours"]),
            "sixes": int(row["sixes"]),
            "sr": float(row["sr"]),
            "avg": float(row["avg"]) if row["avg"] != float("inf") else 0,
        })
    return results


# ─── Player Career Stats (for Milestones) ────────────────────────────────────

@st.cache_data(ttl=CACHE_TTL_SECONDS, show_spinner=False)
def build_batting_records() -> pd.DataFrame:
    """Aggregate career batting stats for every batter."""
    df = load_deliveries()
    df["is_legal_ball"] = df["wides"].isna().astype(int)
    df["is_six"] = (df["runs_off_bat"] == 6).astype(int)
    df["is_four"] = (df["runs_off_bat"] == 4).astype(int)

    bowlers_wkt = {"bowled", "caught", "caught and bowled", "lbw", "stumped", "hit wicket", "run out"}
    df["is_dismissed"] = df["wicket_type"].notna().astype(int)

    # Innings-level first for counting innings / fifties / hundreds
    innings_agg = (
        df.groupby(["striker", "match_id", "innings"])
        .agg(runs=("runs_off_bat", "sum"))
        .reset_index()
    )
    innings_agg["is_fifty"] = ((innings_agg["runs"] >= 50) & (innings_agg["runs"] < 100)).astype(int)
    innings_agg["is_hundred"] = (innings_agg["runs"] >= 100).astype(int)

    innings_counts = (
        innings_agg.groupby("striker")
        .agg(
            innings=("runs", "count"),
            fifties=("is_fifty", "sum"),
            hundreds=("is_hundred", "sum"),
        )
        .reset_index()
    )

    career = (
        df.groupby("striker")
        .agg(
            total_runs=("runs_off_bat", "sum"),
            balls_faced=("is_legal_ball", "sum"),
            sixes=("is_six", "sum"),
            fours=("is_four", "sum"),
            dismissals=("is_dismissed", "sum"),
        )
        .reset_index()
    )

    career = career.merge(innings_counts, on="striker", how="left")
    career["sr"] = (career["total_runs"] / career["balls_faced"] * 100).round(1)
    career["avg"] = career.apply(
        lambda r: round(r["total_runs"] / r["dismissals"], 2) if r["dismissals"] > 0 else 0,
        axis=1,
    )

    # Add latest team
    latest_team = (
        df.sort_values("start_date")
        .drop_duplicates("striker", keep="last")[["striker", "batting_team"]]
    )
    latest_team["team_code"] = latest_team["batting_team"].map(_code)
    career = career.merge(latest_team[["striker", "team_code"]], on="striker", how="left")

    return career


@st.cache_data(ttl=CACHE_TTL_SECONDS, show_spinner=False)
def build_bowling_records() -> pd.DataFrame:
    """Aggregate career bowling stats for every bowler."""
    df = load_deliveries()
    bowlers_wkt = {"bowled", "caught", "caught and bowled", "lbw", "stumped", "hit wicket"}
    df["is_bowler_wicket"] = df["wicket_type"].isin(bowlers_wkt).astype(int)
    df["total_runs_conceded"] = df["runs_off_bat"].fillna(0) + df["wides"].fillna(0) + df["noballs"].fillna(0)
    df["is_legal_ball"] = df["wides"].isna().astype(int)
    df["is_dot"] = ((df["runs_off_bat"] == 0) & df["wides"].isna() & df["noballs"].isna()).astype(int)

    career = (
        df.groupby("bowler")
        .agg(
            wickets=("is_bowler_wicket", "sum"),
            runs_conceded=("total_runs_conceded", "sum"),
            balls_bowled=("is_legal_ball", "sum"),
            dots=("is_dot", "sum"),
        )
        .reset_index()
    )
    career["economy"] = (career["runs_conceded"] / (career["balls_bowled"] / 6)).round(2)
    career["avg"] = career.apply(
        lambda r: round(r["runs_conceded"] / r["wickets"], 2) if r["wickets"] > 0 else 0,
        axis=1,
    )

    latest_team = (
        df.sort_values("start_date")
        .drop_duplicates("bowler", keep="last")[["bowler", "bowling_team"]]
    )
    latest_team["team_code"] = latest_team["bowling_team"].map(_code)
    career = career.merge(latest_team[["bowler", "team_code"]], on="bowler", how="left")

    return career


def build_milestones(team_code: str = None) -> list[dict]:
    """
    Build milestone data dynamically from career stats.
    Only includes players in the 2026 squads (not historical team assignment).
    Returns a list of approaching milestone dicts.
    """
    from data import TEAMS as _TEAMS

    bat = build_batting_records()
    bowl = build_bowling_records()

    # Build player -> 2026 team mapping from squad data
    player_to_team: dict[str, str] = {}
    for code, meta in _TEAMS.items():
        for name in meta.get("squad_2026", set()):
            player_to_team[name] = code

    # Only keep players who are in a 2026 squad
    bat = bat[bat["striker"].isin(player_to_team)].copy()
    bowl = bowl[bowl["bowler"].isin(player_to_team)].copy()

    # Override team_code with the actual 2026 team
    bat["team_code"] = bat["striker"].map(player_to_team)
    bowl["team_code"] = bowl["bowler"].map(player_to_team)

    milestones = []
    watchlist = []

    # ── Batting milestones (runs only, multiples of 500, show if ≤50 needed) ─
    for _, row in bat.iterrows():
        if team_code and row.get("team_code") != team_code:
            continue
        val = int(row["total_runs"])
        if val < 450:
            continue
        next_500 = ((val // 500) + 1) * 500
        needed = next_500 - val
        label = f"{next_500:,} IPL Runs"
        entry = {
            "player": row["striker"],
            "team": row.get("team_code", ""),
            "milestone": label,
            "current": f"{val:,} runs",
            "needed": f"{needed} runs",
            "detail": f"Currently at {val:,}, needs {needed} more to reach {next_500:,}",
            "icon": "🏏",
            "_needed_num": needed,
        }
        if needed <= 50:
            milestones.append(entry)
        elif needed <= 200:
            watchlist.append(entry)

    # ── Bowling milestones (wickets only, multiples of 50, show if ≤5 needed) ─
    for _, row in bowl.iterrows():
        if team_code and row.get("team_code") != team_code:
            continue
        val = int(row["wickets"])
        if val < 45:
            continue
        next_50 = ((val // 50) + 1) * 50
        needed = next_50 - val
        label = f"{next_50} IPL Wickets"
        entry = {
            "player": row["bowler"],
            "team": row.get("team_code", ""),
            "milestone": label,
            "current": f"{val} wickets",
            "needed": f"{needed} wickets",
            "detail": f"Currently at {val}, needs {needed} more to reach {next_50}",
            "icon": "⚾",
            "_needed_num": needed,
        }
        if needed <= 5:
            milestones.append(entry)
        elif needed <= 20:
            watchlist.append(entry)

    # Sort by how close they are (least needed first)
    milestones.sort(key=lambda m: m["_needed_num"])
    watchlist.sort(key=lambda m: m["_needed_num"])

    # Clean internal key before returning
    for m in milestones:
        m.pop("_needed_num", None)
    for m in watchlist:
        m.pop("_needed_num", None)
        m["icon"] = "👀"

    return {"imminent": milestones[:15], "watchlist": watchlist[:15]}


# ─── Top Batters / Bowlers for a Team ─────────────────────────────────────────

def get_top_batters(team_code: str, top_n: int = 5) -> list[dict]:
    """Return top N run scorers for a team (current squad mapping)."""
    bat = build_batting_records()
    team_bat = bat[bat["team_code"] == team_code].sort_values("total_runs", ascending=False).head(top_n)
    return team_bat.to_dict("records")


def get_top_bowlers(team_code: str, top_n: int = 5) -> list[dict]:
    """Return top N wicket takers for a team."""
    bowl = build_bowling_records()
    team_bowl = bowl[bowl["team_code"] == team_code].sort_values("wickets", ascending=False).head(top_n)
    return team_bowl.to_dict("records")


# ─── All Batter vs Bowler (for Milestones page) ──────────────────────────────

def get_top_matchups(min_balls: int = 30, top_n: int = 15) -> list[dict]:
    """Return the most significant batter vs bowler matchups across IPL."""
    bvb = build_batter_vs_bowler()
    mask = bvb["batting_team_code"].isin(CURRENT_TEAMS) & bvb["bowling_team_code"].isin(CURRENT_TEAMS)
    relevant = bvb[mask & (bvb["balls"] >= min_balls)].copy()
    relevant = relevant.sort_values("balls", ascending=False).head(top_n)

    results = []
    for _, row in relevant.iterrows():
        results.append({
            "batter": row["striker"],
            "batter_team": row["batting_team_code"],
            "bowler": row["bowler"],
            "bowler_team": row["bowling_team_code"],
            "balls": int(row["balls"]),
            "runs": int(row["runs"]),
            "dismissals": int(row["dismissals"]),
            "dots": int(row["dots"]),
            "fours": int(row["fours"]),
            "sixes": int(row["sixes"]),
            "sr": float(row["sr"]),
            "avg": float(row["avg"]) if row["avg"] != float("inf") else 0,
        })
    return results


# ─── Player Search & Single Matchup Lookup ────────────────────────────────────

@st.cache_data(ttl=CACHE_TTL_SECONDS, show_spinner=False)
def get_all_batter_names() -> list[str]:
    """Return all batter names sorted alphabetically (at least 6 balls in some matchup)."""
    bvb = _build_bvb_by_players()
    return sorted(bvb[bvb["balls"] >= 6]["striker"].unique().tolist())


@st.cache_data(ttl=CACHE_TTL_SECONDS, show_spinner=False)
def get_all_bowler_names() -> list[str]:
    """Return all bowler names sorted alphabetically (at least 6 balls in some matchup)."""
    bvb = _build_bvb_by_players()
    return sorted(bvb[bvb["balls"] >= 6]["bowler"].unique().tolist())


def lookup_matchup(batter: str, bowler: str) -> dict | None:
    """
    Look up the complete IPL matchup between a specific batter and bowler.
    Returns None if fewer than 1 ball faced (no data).
    Uses raw deliveries for full granularity (no 6-ball minimum).
    """
    df = load_deliveries()
    mask = (df["striker"] == batter) & (df["bowler"] == bowler)
    sub = df[mask]
    if sub.empty:
        return None

    bowlers_wkt = {"bowled", "caught", "caught and bowled", "lbw", "stumped", "hit wicket"}
    legal = sub[sub["wides"].isna()]
    balls = len(legal)
    runs = int(sub["runs_off_bat"].sum())
    dismissals = int(sub["wicket_type"].isin(bowlers_wkt).sum())
    dots = int((legal["runs_off_bat"] == 0).sum())
    fours = int((sub["runs_off_bat"] == 4).sum())
    sixes = int((sub["runs_off_bat"] == 6).sum())
    sr = round(runs / balls * 100, 1) if balls else 0.0
    avg = round(runs / dismissals, 1) if dismissals else 0.0

    seasons = sorted(sub["season"].dropna().unique().tolist())
    matches = sub["match_id"].nunique()

    # per-innings breakdown
    innings_list = []
    for (mid, inn), grp in sub.groupby(["match_id", "innings"]):
        grp_legal = grp[grp["wides"].isna()]
        inn_runs = int(grp["runs_off_bat"].sum())
        inn_balls = len(grp_legal)
        inn_dis = int(grp["wicket_type"].isin(bowlers_wkt).sum())
        inn_date = str(grp["start_date"].iloc[0]) if "start_date" in grp.columns else ""
        innings_list.append({
            "match_id": str(mid), "innings": int(inn),
            "runs": inn_runs, "balls": inn_balls,
            "dismissed": inn_dis > 0, "date": inn_date,
        })
    innings_list.sort(key=lambda x: x["date"], reverse=True)

    return {
        "batter": batter, "bowler": bowler,
        "balls": balls, "runs": runs, "dismissals": dismissals,
        "dots": dots, "fours": fours, "sixes": sixes,
        "sr": sr, "avg": avg, "matches": matches,
        "seasons": seasons, "innings": innings_list,
    }


# ─── Bowler Strengths (all batters a bowler has dismissed) ─────────────────────

def get_bowler_strengths(bowler: str, min_dismissals: int = 2) -> list[dict]:
    """
    Return all batters this bowler has dismissed, sorted by dismissals desc.
    Only includes matchups with at least `min_dismissals`.
    """
    bvb = _build_bvb_by_players()
    sub = bvb[(bvb["bowler"] == bowler) & (bvb["dismissals"] >= min_dismissals)].copy()
    sub = sub.sort_values(["dismissals", "balls"], ascending=[False, False])

    results = []
    for _, row in sub.iterrows():
        results.append({
            "batter": row["striker"],
            "balls": int(row["balls"]),
            "runs": int(row["runs"]),
            "dismissals": int(row["dismissals"]),
            "dots": int(row["dots"]),
            "fours": int(row["fours"]),
            "sixes": int(row["sixes"]),
            "sr": float(row["sr"]),
            "avg": float(row["avg"]) if row["avg"] != float("inf") else 0,
        })
    return results


# ─── Batter vs Team (aggregated + innings breakdown) ──────────────────────────

def get_batter_vs_team(batter: str, team_code: str) -> dict | None:
    """
    Aggregated batting stats for a batter against a specific team,
    plus per-innings breakdown sorted newest first.
    """
    df = load_deliveries()
    df["bowling_team_code"] = df["bowling_team"].map(_code)
    sub = df[(df["striker"] == batter) & (df["bowling_team_code"] == team_code)]
    if sub.empty:
        return None

    bowlers_wkt = {"bowled", "caught", "caught and bowled", "lbw", "stumped", "hit wicket"}
    legal = sub[sub["wides"].isna()]
    balls = len(legal)
    runs = int(sub["runs_off_bat"].sum())
    dismissals = int(sub["wicket_type"].isin(bowlers_wkt).sum())
    dots = int((legal["runs_off_bat"] == 0).sum())
    fours = int((sub["runs_off_bat"] == 4).sum())
    sixes = int((sub["runs_off_bat"] == 6).sum())
    sr = round(runs / balls * 100, 1) if balls else 0.0
    avg = round(runs / dismissals, 1) if dismissals else 0.0
    matches = sub["match_id"].nunique()

    innings_list = []
    for (mid, inn), grp in sub.groupby(["match_id", "innings"]):
        grp_legal = grp[grp["wides"].isna()]
        inn_runs = int(grp["runs_off_bat"].sum())
        inn_balls = len(grp_legal)
        inn_dis = int(grp["wicket_type"].isin(bowlers_wkt).sum())
        inn_date = str(grp["start_date"].iloc[0]) if "start_date" in grp.columns else ""
        inn_venue = str(grp["venue"].iloc[0]) if "venue" in grp.columns else ""
        inn_fours = int((grp["runs_off_bat"] == 4).sum())
        inn_sixes = int((grp["runs_off_bat"] == 6).sum())
        innings_list.append({
            "match_id": str(mid), "innings": int(inn),
            "runs": inn_runs, "balls": inn_balls,
            "dismissed": inn_dis > 0, "date": inn_date,
            "venue": inn_venue, "fours": inn_fours, "sixes": inn_sixes,
        })
    innings_list.sort(key=lambda x: x["date"], reverse=True)

    return {
        "batter": batter, "team": team_code,
        "balls": balls, "runs": runs, "dismissals": dismissals,
        "dots": dots, "fours": fours, "sixes": sixes,
        "sr": sr, "avg": avg, "matches": matches,
        "innings": innings_list,
    }
