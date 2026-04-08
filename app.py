"""
IPL 2026 Match Analysis Dashboard
All historical stats are built dynamically from CricSheet ball-by-ball data.
Schedule & team metadata are static. Data auto-refreshes every 12 hours.
"""

import streamlit as st
from datetime import datetime, date

from data import TEAMS, SCHEDULE, get_upcoming_matches
from data_builder import (
    get_h2h, get_h2h_match_results, build_venue_stats,
    get_matchups_for_teams, get_squad_matchups,
    build_milestones, get_top_matchups,
    build_batting_records, build_bowling_records,
    get_all_batter_names, get_all_bowler_names, lookup_matchup,
    get_bowler_strengths, get_batter_vs_team, CURRENT_TEAMS,
)
from logos import get_logo_svg

# ─── Page Config ──────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="IPL 2026 Analysis Hub",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ───────────────────────────────────────────────────────────────

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;900&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

.main-header {
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
    padding: 2rem 2.5rem; border-radius: 16px; margin-bottom: 2rem;
    text-align: center; border: 1px solid rgba(255,255,255,0.05);
}
.main-header h1 { color: #FFD700; font-size: 2.4rem; font-weight: 900; margin: 0; letter-spacing: 1px; }
.main-header p  { color: #a0aec0; font-size: 1rem; margin: 0.5rem 0 0 0; }

.hud-card {
    background: linear-gradient(145deg, #1e293b, #0f172a);
    border: 1px solid #334155; border-radius: 14px; padding: 1.3rem 1.5rem;
    text-align: center; transition: transform 0.2s ease, box-shadow 0.2s ease;
    min-height: 120px; display: flex; flex-direction: column; justify-content: center;
}
.hud-card:hover { transform: translateY(-3px); box-shadow: 0 8px 25px rgba(0,0,0,0.4); }
.hud-number {
    font-size: 2.4rem; font-weight: 900; line-height: 1.1;
}
.hud-label { font-size: 0.8rem; color: #94a3b8; text-transform: uppercase; letter-spacing: 1.5px; margin-top: 0.4rem; font-weight: 600; }
.hud-sub   { font-size: 0.75rem; color: #64748b; margin-top: 0.2rem; }

.match-card {
    background: linear-gradient(145deg, #1e293b, #0f172a);
    border: 1px solid #334155; border-radius: 14px; padding: 1.5rem; margin-bottom: 1rem;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.match-card:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(0,0,0,0.3); border-color: #FFD700; }
.match-card .match-num { font-size: 0.7rem; color: #64748b; text-transform: uppercase; letter-spacing: 2px; font-weight: 700; }
.match-card .teams-row { display: flex; align-items: center; justify-content: center; gap: 1rem; margin: 0.8rem 0; }
.match-card .team-name { font-size: 1.1rem; font-weight: 800; color: #e2e8f0; }
.match-card .vs { font-size: 0.9rem; color: #FFD700; font-weight: 900; }
.match-card .match-info { font-size: 0.78rem; color: #94a3b8; text-align: center; line-height: 1.5; }

.h2h-container {
    background: linear-gradient(145deg, #1e293b, #0f172a);
    border: 1px solid #334155; border-radius: 16px; padding: 2rem; margin: 1rem 0;
}
.h2h-vs { display: flex; align-items: center; justify-content: center; gap: 2rem; margin: 1rem 0; }
.h2h-team { text-align: center; }
.h2h-team-name { font-size: 1rem; font-weight: 700; color: #e2e8f0; margin-top: 0.5rem; }

.venue-card {
    background: linear-gradient(145deg, #1e293b, #0f172a);
    border: 1px solid #334155; border-radius: 14px; padding: 1.5rem;
}
.venue-name { font-size: 1.2rem; font-weight: 800; color: #FFD700; margin-bottom: 0.5rem; }

.milestone-card {
    background: linear-gradient(145deg, #1e293b, #0f172a);
    border: 1px solid #334155; border-radius: 14px; padding: 1.2rem 1.5rem; margin-bottom: 0.8rem;
    display: flex; align-items: center; gap: 1rem;
}
.milestone-icon { font-size: 2rem; }
.milestone-body h4 { margin: 0; color: #e2e8f0; font-size: 0.95rem; }
.milestone-body .player-name { color: #FFD700; font-weight: 700; }
.milestone-body .needed-badge {
    display: inline-block; background: linear-gradient(135deg, #FFD700, #FFA500);
    color: #000; font-size: 0.72rem; font-weight: 800; padding: 2px 10px;
    border-radius: 20px; margin-top: 0.3rem;
}
.milestone-body p { margin: 0.25rem 0 0 0; font-size: 0.78rem; color: #94a3b8; }

.matchup-card {
    background: linear-gradient(145deg, #1e293b, #0f172a);
    border: 1px solid #334155; border-radius: 14px; padding: 1.3rem 1.5rem; margin-bottom: 1rem;
}
.matchup-title { font-size: 1rem; font-weight: 800; color: #e2e8f0; }

.section-header {
    font-size: 1.3rem; font-weight: 800; color: #FFD700;
    margin: 1.5rem 0 0.8rem 0; padding-bottom: 0.4rem; border-bottom: 2px solid #334155;
}
.today-badge {
    display: inline-block; background: linear-gradient(135deg, #10b981, #059669);
    color: #fff; font-size: 0.68rem; font-weight: 800; padding: 2px 10px;
    border-radius: 20px; text-transform: uppercase; letter-spacing: 1px;
}
.playoff-badge {
    display: inline-block; background: linear-gradient(135deg, #8b5cf6, #7c3aed);
    color: #fff; font-size: 0.68rem; font-weight: 800; padding: 2px 10px;
    border-radius: 20px; text-transform: uppercase; letter-spacing: 1px;
}
[data-testid="stSidebar"] { background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%); }
.stApp { background: #0a0e1a; }
</style>
""", unsafe_allow_html=True)

# ─── Header ───────────────────────────────────────────────────────────────────

st.markdown("""
<div class="main-header">
    <h1>🏏 IPL 2026 ANALYSIS HUB</h1>
    <p>Live CricSheet Data • Head-to-Head • Milestones • Venue Insights • Player Matchups</p>
    <p style="font-size:0.72rem; color:#64748b; margin-top:0.4rem;">
        Data refreshes every 12 hours from cricsheet.org (ball-by-ball since 2008)
    </p>
</div>
""", unsafe_allow_html=True)


# ─── Sidebar ──────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("### 🗂 Navigation")
    page = st.radio(
        "Select Section",
        ["📅 Upcoming Matches", "🔍 Match Preview", "🏏 Player Matchup", "🎳 Bowler Strengths", "🏏 Batter vs Team", "📊 All Milestones", "🏟 Venue Explorer"],
        label_visibility="collapsed",
    )
    st.markdown("---")
    st.markdown("### 🏆 IPL 2026 Quick Info")
    st.markdown("""
    - **Season:** 19th Edition
    - **Dates:** Mar 28 – May 31
    - **Matches:** 70 League + 4 Playoffs
    - **Teams:** 10
    - **Defending Champs:** RCB 🏆
    - **Groups:** A & B
    """)
    st.markdown("---")
    st.markdown(
        "<p style='color:#64748b; font-size:0.72rem; text-align:center;'>"
        "Source: CricSheet.org (ball-by-ball)<br>Schedule: iplt20.com / Wisden"
        "</p>",
        unsafe_allow_html=True,
    )


# ─── Helper Functions ─────────────────────────────────────────────────────────

def render_hud(number, label, sub="", color="#FFD700"):
    return f"""
    <div class="hud-card">
        <div class="hud-number" style="color:{color};">{number}</div>
        <div class="hud-label">{label}</div>
        <div class="hud-sub">{sub}</div>
    </div>
    """

def format_match_date(date_str):
    return datetime.strptime(date_str, "%Y-%m-%d").strftime("%a, %b %d %Y")

def is_today(date_str):
    return datetime.strptime(date_str, "%Y-%m-%d").date() == date.today()


# ═══════════════════════════════════════════════════════════════════════════════
#  PAGE: Upcoming Matches
# ═══════════════════════════════════════════════════════════════════════════════

if page == "📅 Upcoming Matches":
    upcoming = get_upcoming_matches()

    st.markdown('<div class="section-header">📅 Upcoming IPL 2026 Matches</div>', unsafe_allow_html=True)

    total_matches = len(SCHEDULE)
    played = len([m for m in SCHEDULE if datetime.strptime(m["date"], "%Y-%m-%d").date() < date.today()])
    remaining = total_matches - played

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(render_hud(total_matches, "Total Matches", "League + Playoffs"), unsafe_allow_html=True)
    with c2:
        st.markdown(render_hud(played, "Played", "Completed so far", "#10b981"), unsafe_allow_html=True)
    with c3:
        st.markdown(render_hud(remaining, "Remaining", "Still to play", "#3b82f6"), unsafe_allow_html=True)
    with c4:
        st.markdown(render_hud("10", "Teams", "2 Groups", "#a855f7"), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    filter_team = st.selectbox("Filter by Team", ["All Teams"] + [f"{v['short']} — {v['name']}" for v in TEAMS.values()])

    if filter_team != "All Teams":
        fc = filter_team.split(" — ")[0]
        upcoming = [m for m in upcoming if m["team1"] == fc or m["team2"] == fc]

    show_count = st.slider("Matches to display", 5, min(len(upcoming), 70), 15)

    for m in upcoming[:show_count]:
        t1, t2 = m["team1"], m["team2"]
        stage = m.get("stage", "")
        today_tag = '<span class="today-badge">TODAY</span> ' if is_today(m["date"]) else ""
        stage_tag = f'<span class="playoff-badge">{stage}</span> ' if stage else ""
        logo1 = get_logo_svg(t1, 50) if t1 != "TBD" else ""
        logo2 = get_logo_svg(t2, 50) if t2 != "TBD" else ""
        n1 = TEAMS.get(t1, {}).get("name", t1)
        n2 = TEAMS.get(t2, {}).get("name", t2)

        st.markdown(f"""
        <div class="match-card">
            <div class="match-num">Match {m['match']} {today_tag}{stage_tag}</div>
            <div class="teams-row">
                {logo1} <span class="team-name">{n1}</span>
                <span class="vs">VS</span>
                <span class="team-name">{n2}</span> {logo2}
            </div>
            <div class="match-info">
                📅 {format_match_date(m['date'])} &nbsp;•&nbsp; 🕐 {m['time']} IST &nbsp;•&nbsp; 🏟 {m['venue']}
            </div>
        </div>
        """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
#  PAGE: Match Preview  (H2H fix: use session_state key for stable selectbox)
# ═══════════════════════════════════════════════════════════════════════════════

elif page == "🔍 Match Preview":
    st.markdown('<div class="section-header">🔍 Match Preview & Deep Dive</div>', unsafe_allow_html=True)

    upcoming = get_upcoming_matches()
    league_matches = [m for m in upcoming if m["team1"] != "TBD"]

    if not league_matches:
        st.info("No upcoming league matches to preview.")
        st.stop()

    match_labels = [
        f"Match {m['match']}: {m['team1']} vs {m['team2']} — {format_match_date(m['date'])}"
        for m in league_matches
    ]

    # Stable key prevents rerender from losing H2H data
    if "preview_match_idx" not in st.session_state:
        st.session_state.preview_match_idx = 0

    selected_idx = st.selectbox(
        "Choose a Match",
        range(len(match_labels)),
        format_func=lambda i: match_labels[i],
        key="preview_match_idx",
    )

    selected = league_matches[selected_idx]
    t1, t2 = selected["team1"], selected["team2"]
    team1_data, team2_data = TEAMS[t1], TEAMS[t2]
    logo1, logo2 = get_logo_svg(t1, 70), get_logo_svg(t2, 70)

    # ── Match Header ──────────────────────────────────────────────────────
    today_tag = '<span class="today-badge">LIVE TODAY</span>' if is_today(selected["date"]) else ""
    st.markdown(f"""
    <div class="h2h-container">
        <div style="text-align:center; margin-bottom:0.5rem;">
            <span class="match-num">MATCH {selected['match']} {today_tag}</span>
        </div>
        <div class="h2h-vs">
            <div class="h2h-team">{logo1}<div class="h2h-team-name">{team1_data['name']}</div></div>
            <div style="font-size:1.8rem; font-weight:900; color:#FFD700;">VS</div>
            <div class="h2h-team">{logo2}<div class="h2h-team-name">{team2_data['name']}</div></div>
        </div>
        <div class="match-info" style="margin-top:1rem;">
            📅 {format_match_date(selected['date'])} &nbsp;•&nbsp; 🕐 {selected['time']} IST<br>
            🏟 {selected['venue']}
        </div>
    </div>
    """, unsafe_allow_html=True)

    c1_color, c2_color = team1_data["primary_color"], team2_data["primary_color"]

    # ── Tabbed Layout ─────────────────────────────────────────────────────
    tab_h2h, tab_venue, tab_matchups, tab_milestones = st.tabs([
        "⚔️ Head-to-Head",
        "🏟 Venue Analysis",
        "⚡ Batter vs Bowler Matchups",
        "🎯 Milestones",
    ])

    # helper to render a single match-result row
    def _fmt_h2h_date(raw):
        try:
            dt = datetime.strptime(str(raw).split(" ")[0], "%Y-%m-%d")
            return dt.strftime("%B %d, %Y")
        except (ValueError, IndexError):
            return str(raw)

    def _render_result_row(mr):
        winner_code = mr["winner"]
        badge_color = c1_color if winner_code == t1 else (c2_color if winner_code == t2 else "#64748b")
        winner_logo = get_logo_svg(winner_code, 24) if winner_code else ""
        display_date = _fmt_h2h_date(mr["date"])
        st.markdown(f"""
        <div style="display:flex; align-items:center; gap:0.7rem; padding:0.6rem 0.8rem;
                    background:#0f172a; border-radius:10px; margin-bottom:0.4rem;
                    border-left: 4px solid {badge_color};">
            <div style="min-width:28px; text-align:center;">{winner_logo}</div>
            <div style="flex:1;">
                <div style="font-size:0.88rem; font-weight:700; color:#e2e8f0;">{mr['result_text']}</div>
                <div style="font-size:0.72rem; color:#94a3b8;">📅 {display_date} &nbsp;•&nbsp; 🏟 {mr['venue']}</div>
            </div>
            <div style="background:{badge_color}22; color:{badge_color}; font-size:0.68rem;
                        font-weight:800; padding:2px 8px; border-radius:12px; white-space:nowrap;">{mr['season']}</div>
        </div>
        """, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════
    #  TAB 1: HEAD-TO-HEAD
    # ══════════════════════════════════════════════════════════════════════
    with tab_h2h:
        st.markdown('<div class="section-header">⚔️ Head-to-Head Record (All-Time IPL)</div>', unsafe_allow_html=True)

        h2h = get_h2h(t1, t2)

        col_a, col_b, col_c = st.columns([2, 1, 2])
        with col_a:
            st.markdown(render_hud(h2h["team1_wins"], f"{t1} WINS", team1_data["name"], c1_color), unsafe_allow_html=True)
        with col_b:
            st.markdown(render_hud(h2h["total"], "TOTAL", "All-Time Matches", "#94a3b8"), unsafe_allow_html=True)
        with col_c:
            st.markdown(render_hud(h2h["team2_wins"], f"{t2} WINS", team2_data["name"], c2_color), unsafe_allow_html=True)

        t1_pct = (h2h["team1_wins"] / h2h["total"] * 100) if h2h["total"] > 0 else 50
        t2_pct = 100 - t1_pct
        st.markdown(f"""
        <div style="display:flex; height:14px; border-radius:7px; overflow:hidden; margin:1rem 0;">
            <div style="width:{t1_pct}%; background:{c1_color};"></div>
            <div style="width:{t2_pct}%; background:{c2_color};"></div>
        </div>
        <p style="text-align:center; color:#94a3b8; font-size:0.85rem;">
            <strong style="color:{c1_color}">{t1}: {h2h['team1_wins']}</strong>
            &nbsp;&nbsp;|&nbsp;&nbsp; Played: {h2h['total']}
            &nbsp;&nbsp;|&nbsp;&nbsp;
            <strong style="color:{c2_color}">{t2}: {h2h['team2_wins']}</strong>
        </p>
        """, unsafe_allow_html=True)

        # Last 5 results shown directly, rest in collapsible
        match_results = get_h2h_match_results(t1, t2)
        if match_results:
            st.markdown(
                f'<div class="section-header" style="font-size:1.1rem;">📋 Last {min(5, len(match_results))} Results</div>',
                unsafe_allow_html=True,
            )
            for mr in match_results[:5]:
                _render_result_row(mr)

            if len(match_results) > 5:
                with st.expander(f"📋 View All {len(match_results)} Match Results ({t1} vs {t2})", expanded=False):
                    for mr in match_results[5:]:
                        _render_result_row(mr)

        # Key Players
        st.markdown('<div class="section-header">🌟 Key Players to Watch</div>', unsafe_allow_html=True)
        kp1, kp2 = st.columns(2)
        with kp1:
            st.markdown(f"""
            <div class="venue-card">
                <div class="venue-name" style="color:{c1_color}">{logo1} {team1_data['name']}</div>
                <div style="font-size:0.85rem; color:#94a3b8; margin-top:0.3rem;">
                    <strong>Captain:</strong> {team1_data['captain']}<br>
                    <strong>Coach:</strong> {team1_data['coach']}<br>
                    <strong>Home:</strong> {team1_data['home_ground']}<br>
                    <strong>Key Players:</strong> {', '.join(team1_data['key_players'])}
                </div>
            </div>
            """, unsafe_allow_html=True)
        with kp2:
            st.markdown(f"""
            <div class="venue-card">
                <div class="venue-name" style="color:{c2_color}">{logo2} {team2_data['name']}</div>
                <div style="font-size:0.85rem; color:#94a3b8; margin-top:0.3rem;">
                    <strong>Captain:</strong> {team2_data['captain']}<br>
                    <strong>Coach:</strong> {team2_data['coach']}<br>
                    <strong>Home:</strong> {team2_data['home_ground']}<br>
                    <strong>Key Players:</strong> {', '.join(team2_data['key_players'])}
                </div>
            </div>
            """, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════
    #  TAB 2: VENUE ANALYSIS
    # ══════════════════════════════════════════════════════════════════════
    with tab_venue:
        st.markdown('<div class="section-header">🏟 Venue Analysis</div>', unsafe_allow_html=True)

        all_venues = build_venue_stats()
        venue_key = selected["venue"]
        venue_data = all_venues.get(venue_key)
        if not venue_data:
            for vk, vd in all_venues.items():
                if any(word in vk.lower() for word in venue_key.lower().split(",")[0].split()[:2]):
                    venue_data = vd
                    venue_key = vk
                    break

        if venue_data:
            vc1, vc2, vc3, vc4 = st.columns(4)
            with vc1:
                st.markdown(render_hud(venue_data["matches"], "IPL Matches", "At this venue"), unsafe_allow_html=True)
            with vc2:
                st.markdown(render_hud(f"{venue_data['bat_first_pct']}%", "Bat First Win", "", "#10b981"), unsafe_allow_html=True)
            with vc3:
                st.markdown(render_hud(f"{venue_data['bat_second_pct']}%", "Chase Win", "", "#3b82f6"), unsafe_allow_html=True)
            with vc4:
                st.markdown(render_hud(venue_data["avg_1st_innings"], "Avg 1st Inn", "", "#f59e0b"), unsafe_allow_html=True)

            bf_pct = venue_data["bat_first_pct"]
            bs_pct = venue_data["bat_second_pct"]
            st.markdown(f"""
            <div class="venue-card" style="margin-top:1rem;">
                <div class="venue-name">📍 {venue_key}</div>
                <div style="display:flex; height:14px; border-radius:7px; overflow:hidden; margin:0.8rem 0;">
                    <div style="width:{bf_pct}%; background: linear-gradient(90deg, #10b981, #059669);"></div>
                    <div style="width:{bs_pct}%; background: linear-gradient(90deg, #3b82f6, #2563eb);"></div>
                </div>
                <div style="display:flex; justify-content:space-between; font-size:0.78rem; color:#94a3b8;">
                    <span>🏏 Bat First: {bf_pct}% ({venue_data['bat_first_wins']}W)</span>
                    <span>🎯 Chase: {bs_pct}% ({venue_data['bat_second_wins']}W)</span>
                </div>
                <div style="margin-top:0.8rem; font-size:0.82rem; color:#e2e8f0;">
                    <strong>Nature:</strong> {venue_data['nature']} &nbsp;|&nbsp;
                    <strong>Avg 2nd Inn:</strong> {venue_data['avg_2nd_innings']}
                </div>
            </div>
            """, unsafe_allow_html=True)

            if bf_pct > 53:
                st.success(f"**Verdict:** This venue favors **defending** ({bf_pct}% bat-first wins). Teams should consider batting first.")
            elif bs_pct > 53:
                st.info(f"**Verdict:** This venue favors **chasing** ({bs_pct}% chase wins). Dew and conditions support the chasing team.")
            else:
                st.warning("**Verdict:** This is a **balanced venue** with no significant advantage.")
        else:
            st.info(f"No CricSheet venue data found for {selected['venue']}. This may be a new IPL venue.")

    # ══════════════════════════════════════════════════════════════════════
    #  TAB 2: BATTER vs BOWLER MATCHUPS (2026 Squad-Filtered)
    # ══════════════════════════════════════════════════════════════════════
    with tab_matchups:
        st.markdown(f'<div class="section-header">⚡ {t1} vs {t2} — Batter vs Bowler (2026 Squads Only)</div>', unsafe_allow_html=True)
        st.markdown(
            "<p style='color:#94a3b8; font-size:0.8rem;'>"
            "Only players in the current 2026 squads are shown. Historical IPL data across all teams.</p>",
            unsafe_allow_html=True,
        )

        matchups = get_squad_matchups(t1, t2, min_balls=3, top_n=15)
        if matchups:
            for mu in matchups:
                bt_color = TEAMS.get(mu["batter_team"], {}).get("primary_color", "#e2e8f0")
                bw_color = TEAMS.get(mu["bowler_team"], {}).get("primary_color", "#e2e8f0")
                bt_logo = get_logo_svg(mu["batter_team"], 22)
                bw_logo = get_logo_svg(mu["bowler_team"], 22)
                st.markdown(f"""
                <div class="matchup-card">
                    <div class="matchup-title">
                        {bt_logo} 🏏 <span style="color:{bt_color}">{mu['batter']}</span>
                        <span style="color:#64748b; font-size:0.75rem;">({mu['batter_team']})</span>
                        &nbsp;vs&nbsp;
                        🎳 <span style="color:{bw_color}">{mu['bowler']}</span>
                        <span style="color:#64748b; font-size:0.75rem;">({mu['bowler_team']})</span> {bw_logo}
                    </div>
                </div>
                """, unsafe_allow_html=True)

                sc1, sc2, sc3, sc4, sc5 = st.columns(5)
                with sc1:
                    st.markdown(render_hud(mu["balls"], "Balls", "", "#94a3b8"), unsafe_allow_html=True)
                with sc2:
                    st.markdown(render_hud(mu["runs"], "Runs", "", "#10b981"), unsafe_allow_html=True)
                with sc3:
                    st.markdown(render_hud(mu["dismissals"], "Dismissals", "", "#ef4444"), unsafe_allow_html=True)
                with sc4:
                    st.markdown(render_hud(f"{mu['sr']}", "Strike Rate", "", "#3b82f6"), unsafe_allow_html=True)
                with sc5:
                    st.markdown(render_hud(mu["dots"], "Dot Balls", "", "#64748b"), unsafe_allow_html=True)
        else:
            st.info("No significant batter vs bowler matchup data found between these teams' 2026 squads (min 6 balls).")

    # ══════════════════════════════════════════════════════════════════════
    #  TAB 3: MILESTONES
    # ══════════════════════════════════════════════════════════════════════
    with tab_milestones:
        st.markdown('<div class="section-header">🎯 Milestones Approaching</div>', unsafe_allow_html=True)

        m1 = build_milestones(t1)
        m2 = build_milestones(t2)

        def _dedup(lists_of_dicts):
            seen = set()
            out = []
            for ms in lists_of_dicts:
                k = (ms["player"], ms["milestone"])
                if k not in seen:
                    seen.add(k)
                    out.append(ms)
            return out

        imminent = _dedup(m1["imminent"] + m2["imminent"])
        watchlist = _dedup(m1["watchlist"] + m2["watchlist"])

        def _render_milestone_card(ms):
            ms_logo = get_logo_svg(ms["team"], 30) if ms["team"] else ""
            st.markdown(f"""
            <div class="milestone-card">
                <div class="milestone-icon">{ms['icon']}</div>
                <div class="milestone-body">
                    <h4>{ms_logo} <span class="player-name">{ms['player']}</span> ({ms['team']}) — {ms['milestone']}</h4>
                    <span class="needed-badge">NEEDS: {ms['needed']}</span>
                    <p>{ms['current']} • {ms['detail']}</p>
                </div>
            </div>
            """, unsafe_allow_html=True)

        if imminent:
            st.markdown(
                "<p style='color:#10b981; font-size:0.85rem; font-weight:700;'>"
                "🔥 IMMINENT — Runs: ≤50 away from 500-multiple &nbsp;|&nbsp; Wickets: ≤5 away from 50-multiple</p>",
                unsafe_allow_html=True,
            )
            for ms in imminent:
                _render_milestone_card(ms)
        else:
            st.info("No imminent milestones (≤50 runs or ≤5 wickets away) for players in this match.")

        if watchlist:
            with st.expander(f"👀 Watchlist — {len(watchlist)} milestone(s) approaching soon"):
                st.markdown(
                    "<p style='color:#94a3b8; font-size:0.8rem;'>"
                    "Runs: ≤200 away from next 500-multiple &nbsp;|&nbsp; Wickets: ≤20 away from next 50-multiple</p>",
                    unsafe_allow_html=True,
                )
                for ms in watchlist:
                    _render_milestone_card(ms)


# ═══════════════════════════════════════════════════════════════════════════════
#  PAGE: Player Matchup (Batter vs Bowler search)
# ═══════════════════════════════════════════════════════════════════════════════

elif page == "🏏 Player Matchup":
    st.markdown('<div class="section-header">🏏 Player Matchup Finder</div>', unsafe_allow_html=True)
    st.markdown(
        "<p style='color:#94a3b8; font-size:0.85rem;'>"
        "Search any batter and bowler to see their all-time IPL head-to-head. "
        "Start typing to filter the list.</p>",
        unsafe_allow_html=True,
    )

    all_batters = get_all_batter_names()
    all_bowlers = get_all_bowler_names()

    col_bat, col_bowl = st.columns(2)
    with col_bat:
        batter_pick = st.selectbox(
            "🏏 Select Batter",
            options=[""] + all_batters,
            index=0,
            key="matchup_batter",
            placeholder="Type to search batter...",
        )
    with col_bowl:
        bowler_pick = st.selectbox(
            "🎳 Select Bowler",
            options=[""] + all_bowlers,
            index=0,
            key="matchup_bowler",
            placeholder="Type to search bowler...",
        )

    if batter_pick and bowler_pick:
        with st.spinner("Crunching ball-by-ball data..."):
            mu = lookup_matchup(batter_pick, bowler_pick)

        if mu and mu["balls"] > 0:
            st.markdown(f"""
            <div class="h2h-container" style="margin-top:1rem;">
                <div style="text-align:center;">
                    <div style="font-size:1.4rem; font-weight:900; color:#e2e8f0;">
                        🏏 <span style="color:#FFD700;">{mu['batter']}</span>
                        &nbsp;vs&nbsp;
                        🎳 <span style="color:#3b82f6;">{mu['bowler']}</span>
                    </div>
                    <p style="color:#94a3b8; font-size:0.82rem; margin-top:0.3rem;">
                        All-Time IPL • {mu['matches']} match(es) • Seasons: {', '.join(str(s) for s in mu['seasons'])}
                    </p>
                </div>
            </div>
            """, unsafe_allow_html=True)

            sc1, sc2, sc3, sc4, sc5, sc6 = st.columns(6)
            with sc1:
                st.markdown(render_hud(mu["balls"], "Balls", "", "#94a3b8"), unsafe_allow_html=True)
            with sc2:
                st.markdown(render_hud(mu["runs"], "Runs", "", "#10b981"), unsafe_allow_html=True)
            with sc3:
                st.markdown(render_hud(mu["dismissals"], "Dismissals", "", "#ef4444"), unsafe_allow_html=True)
            with sc4:
                st.markdown(render_hud(f"{mu['sr']}", "Strike Rate", "", "#3b82f6"), unsafe_allow_html=True)
            with sc5:
                avg_d = f"{mu['avg']}" if mu['avg'] > 0 else "N/A"
                st.markdown(render_hud(avg_d, "Average", "", "#f59e0b"), unsafe_allow_html=True)
            with sc6:
                st.markdown(render_hud(mu["dots"], "Dot Balls", "", "#64748b"), unsafe_allow_html=True)

            # Extra stats row
            ex1, ex2, ex3 = st.columns(3)
            with ex1:
                st.markdown(render_hud(mu["fours"], "Fours", "", "#10b981"), unsafe_allow_html=True)
            with ex2:
                st.markdown(render_hud(mu["sixes"], "Sixes", "", "#a855f7"), unsafe_allow_html=True)
            with ex3:
                dot_pct = round(mu["dots"] / mu["balls"] * 100, 1) if mu["balls"] else 0
                st.markdown(render_hud(f"{dot_pct}%", "Dot Ball %", "", "#64748b"), unsafe_allow_html=True)

            # Innings-by-innings breakdown
            if mu["innings"]:
                def _fmt_inn_date(raw):
                    """Convert '2026-03-29 00:00:00' or '2026-03-29' to 'March 29, 2026'."""
                    try:
                        dt = datetime.strptime(str(raw).split(" ")[0], "%Y-%m-%d")
                        return dt.strftime("%B %d, %Y")
                    except (ValueError, IndexError):
                        return str(raw)

                with st.expander(f"📋 Innings Breakdown ({len(mu['innings'])} encounters)", expanded=False):
                    for ix, inn in enumerate(mu["innings"]):
                        dis_tag = ' <span style="color:#ef4444; font-weight:800;">OUT</span>' if inn["dismissed"] else ""
                        display_date = _fmt_inn_date(inn["date"])
                        st.markdown(f"""
                        <div style="display:flex; align-items:center; gap:0.7rem; padding:0.5rem 0.8rem;
                                    background:#0f172a; border-radius:10px; margin-bottom:0.35rem;
                                    border-left: 4px solid {'#ef4444' if inn['dismissed'] else '#10b981'};">
                            <div style="flex:1;">
                                <span style="font-size:0.88rem; font-weight:700; color:#e2e8f0;">
                                    {inn['runs']} runs off {inn['balls']} balls{dis_tag}
                                </span>
                                <span style="font-size:0.72rem; color:#94a3b8; margin-left:0.8rem;">
                                    SR: {round(inn['runs'] / inn['balls'] * 100, 1) if inn['balls'] else 0}
                                </span>
                            </div>
                            <div style="font-size:0.72rem; color:#64748b;">{display_date}</div>
                        </div>
                        """, unsafe_allow_html=True)

            # Dominance verdict
            st.markdown("<br>", unsafe_allow_html=True)
            if mu["dismissals"] >= 3 and mu["sr"] < 100:
                st.error(f"**Verdict:** 🎳 **{mu['bowler']}** dominates this matchup — {mu['dismissals']} dismissals at SR {mu['sr']}")
            elif mu["dismissals"] == 0 and mu["sr"] > 140 and mu["balls"] >= 12:
                st.success(f"**Verdict:** 🏏 **{mu['batter']}** dominates — {mu['runs']} runs at SR {mu['sr']}, never dismissed")
            elif mu["sr"] > 150:
                st.success(f"**Verdict:** 🏏 **{mu['batter']}** has the edge — SR {mu['sr']} over {mu['balls']} balls")
            elif mu["dismissals"] >= 2 and mu["sr"] < 120:
                st.warning(f"**Verdict:** 🎳 **{mu['bowler']}** has a slight edge — {mu['dismissals']} dismissals, controlled SR {mu['sr']}")
            else:
                st.info("**Verdict:** An evenly-contested matchup — neither player has a decisive advantage.")
        else:
            st.warning(f"No IPL ball-by-ball data found for **{batter_pick}** vs **{bowler_pick}**.")
    elif batter_pick or bowler_pick:
        st.info("Select both a batter and a bowler to view their matchup.")


# ═══════════════════════════════════════════════════════════════════════════════
#  PAGE: Bowler Strengths
# ═══════════════════════════════════════════════════════════════════════════════

elif page == "🎳 Bowler Strengths":
    st.markdown('<div class="section-header">🎳 Bowler Strengths — Dismissal Record</div>', unsafe_allow_html=True)
    st.markdown(
        "<p style='color:#94a3b8; font-size:0.85rem;'>"
        "Select a bowler to see every batter they've dismissed 2+ times in IPL history. "
        "Sorted by most dismissals first.</p>",
        unsafe_allow_html=True,
    )

    all_bowlers = get_all_bowler_names()
    bowler_sel = st.selectbox(
        "🎳 Select Bowler",
        options=[""] + all_bowlers,
        index=0,
        key="bowler_strengths_pick",
        placeholder="Type to search bowler...",
    )

    if bowler_sel:
        strengths = get_bowler_strengths(bowler_sel, min_dismissals=2)
        if strengths:
            st.markdown(
                f"<p style='color:#e2e8f0; font-size:0.95rem; margin:1rem 0 0.5rem;'>"
                f"<strong style='color:#FFD700;'>{bowler_sel}</strong> has dismissed "
                f"<strong>{len(strengths)}</strong> batters 2+ times in IPL</p>",
                unsafe_allow_html=True,
            )

            if "bowler_show_count" not in st.session_state:
                st.session_state.bowler_show_count = 10

            display_count = min(st.session_state.bowler_show_count, len(strengths))

            for i, mu in enumerate(strengths[:display_count]):
                avg_display = f"{mu['avg']:.1f}" if mu['avg'] > 0 else "N/A"
                st.markdown(f"""
                <div class="matchup-card">
                    <div class="matchup-title">
                        <span style="color:#94a3b8; font-size:0.8rem; margin-right:0.5rem;">#{i+1}</span>
                        🏏 <span style="color:#FFD700;">{mu['batter']}</span>
                        &nbsp;—&nbsp;
                        <span style="color:#ef4444; font-weight:800;">{mu['dismissals']} dismissals</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)

                sc1, sc2, sc3, sc4, sc5 = st.columns(5)
                with sc1:
                    st.markdown(render_hud(mu["balls"], "Balls", "", "#94a3b8"), unsafe_allow_html=True)
                with sc2:
                    st.markdown(render_hud(mu["runs"], "Runs", "", "#10b981"), unsafe_allow_html=True)
                with sc3:
                    st.markdown(render_hud(mu["dismissals"], "Dismissals", "", "#ef4444"), unsafe_allow_html=True)
                with sc4:
                    st.markdown(render_hud(f"{mu['sr']}", "Strike Rate", "", "#3b82f6"), unsafe_allow_html=True)
                with sc5:
                    st.markdown(render_hud(mu["dots"], "Dot Balls", "", "#64748b"), unsafe_allow_html=True)

            if display_count < len(strengths):
                remaining = len(strengths) - display_count
                if st.button(f"Load More ({remaining} remaining)", key="bowler_load_more"):
                    st.session_state.bowler_show_count = display_count + 10
                    st.rerun()
        else:
            st.info(f"No batters dismissed 2+ times by **{bowler_sel}** found in IPL data.")


# ═══════════════════════════════════════════════════════════════════════════════
#  PAGE: Batter vs Team
# ═══════════════════════════════════════════════════════════════════════════════

elif page == "🏏 Batter vs Team":
    st.markdown('<div class="section-header">🏏 Batter vs Team — Performance Breakdown</div>', unsafe_allow_html=True)
    st.markdown(
        "<p style='color:#94a3b8; font-size:0.85rem;'>"
        "Select a batter and a team to see aggregated career stats and innings-by-innings breakdown.</p>",
        unsafe_allow_html=True,
    )

    all_batters = get_all_batter_names()
    team_options = [f"{v['short']} — {v['name']}" for v in TEAMS.values()]

    col_bat, col_team = st.columns(2)
    with col_bat:
        bvt_batter = st.selectbox(
            "🏏 Select Batter",
            options=[""] + all_batters,
            index=0,
            key="bvt_batter",
            placeholder="Type to search batter...",
        )
    with col_team:
        bvt_team_label = st.selectbox(
            "🏟 Select Opponent Team",
            options=[""] + team_options,
            index=0,
            key="bvt_team",
            placeholder="Choose team...",
        )

    if bvt_batter and bvt_team_label:
        bvt_team_code = bvt_team_label.split(" — ")[0]
        bvt_team_data = TEAMS.get(bvt_team_code, {})
        team_color = bvt_team_data.get("primary_color", "#FFD700")
        team_logo = get_logo_svg(bvt_team_code, 50)

        with st.spinner("Crunching ball-by-ball data..."):
            bvt = get_batter_vs_team(bvt_batter, bvt_team_code)

        if bvt and bvt["balls"] > 0:
            st.markdown(f"""
            <div class="h2h-container" style="margin-top:1rem;">
                <div style="text-align:center;">
                    <div style="font-size:1.4rem; font-weight:900; color:#e2e8f0;">
                        🏏 <span style="color:#FFD700;">{bvt['batter']}</span>
                        &nbsp;vs&nbsp;
                        {team_logo} <span style="color:{team_color};">{bvt_team_data.get('name', bvt_team_code)}</span>
                    </div>
                    <p style="color:#94a3b8; font-size:0.82rem; margin-top:0.3rem;">
                        All-Time IPL • {bvt['matches']} match(es)
                    </p>
                </div>
            </div>
            """, unsafe_allow_html=True)

            sc1, sc2, sc3, sc4, sc5, sc6 = st.columns(6)
            with sc1:
                st.markdown(render_hud(bvt["balls"], "Balls", "", "#94a3b8"), unsafe_allow_html=True)
            with sc2:
                st.markdown(render_hud(bvt["runs"], "Runs", "", "#10b981"), unsafe_allow_html=True)
            with sc3:
                st.markdown(render_hud(bvt["dismissals"], "Dismissals", "", "#ef4444"), unsafe_allow_html=True)
            with sc4:
                st.markdown(render_hud(f"{bvt['sr']}", "Strike Rate", "", "#3b82f6"), unsafe_allow_html=True)
            with sc5:
                avg_d = f"{bvt['avg']}" if bvt['avg'] > 0 else "N/A"
                st.markdown(render_hud(avg_d, "Average", "", "#f59e0b"), unsafe_allow_html=True)
            with sc6:
                st.markdown(render_hud(bvt["dots"], "Dot Balls", "", "#64748b"), unsafe_allow_html=True)

            ex1, ex2, ex3 = st.columns(3)
            with ex1:
                st.markdown(render_hud(bvt["fours"], "Fours", "", "#10b981"), unsafe_allow_html=True)
            with ex2:
                st.markdown(render_hud(bvt["sixes"], "Sixes", "", "#a855f7"), unsafe_allow_html=True)
            with ex3:
                dot_pct = round(bvt["dots"] / bvt["balls"] * 100, 1) if bvt["balls"] else 0
                st.markdown(render_hud(f"{dot_pct}%", "Dot Ball %", "", "#64748b"), unsafe_allow_html=True)

            # Innings breakdown
            def _fmt_bvt_date(raw):
                try:
                    dt = datetime.strptime(str(raw).split(" ")[0], "%Y-%m-%d")
                    return dt.strftime("%B %d, %Y")
                except (ValueError, IndexError):
                    return str(raw)

            innings = bvt.get("innings", [])
            if innings:
                st.markdown(
                    f'<div class="section-header" style="font-size:1.1rem;">📋 Last {min(5, len(innings))} Innings</div>',
                    unsafe_allow_html=True,
                )

                def _render_inn_row(inn):
                    dis_tag = ' <span style="color:#ef4444; font-weight:800;">OUT</span>' if inn["dismissed"] else ""
                    inn_sr = round(inn['runs'] / inn['balls'] * 100, 1) if inn['balls'] else 0
                    display_date = _fmt_bvt_date(inn["date"])
                    venue = inn.get("venue", "")
                    extras = []
                    if inn.get("fours"): extras.append(f"{inn['fours']}×4")
                    if inn.get("sixes"): extras.append(f"{inn['sixes']}×6")
                    extras_str = f" ({', '.join(extras)})" if extras else ""
                    st.markdown(f"""
                    <div style="display:flex; align-items:center; gap:0.7rem; padding:0.6rem 0.8rem;
                                background:#0f172a; border-radius:10px; margin-bottom:0.4rem;
                                border-left: 4px solid {'#ef4444' if inn['dismissed'] else '#10b981'};">
                        <div style="flex:1;">
                            <div style="font-size:0.92rem; font-weight:700; color:#e2e8f0;">
                                {inn['runs']} off {inn['balls']} balls{extras_str}{dis_tag}
                            </div>
                            <div style="font-size:0.72rem; color:#94a3b8;">
                                SR: {inn_sr} &nbsp;•&nbsp; 📅 {display_date} &nbsp;•&nbsp; 🏟 {venue}
                            </div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                for inn in innings[:5]:
                    _render_inn_row(inn)

                if len(innings) > 5:
                    with st.expander(f"📋 View All {len(innings)} Innings", expanded=False):
                        for inn in innings[5:]:
                            _render_inn_row(inn)
        else:
            st.warning(f"No IPL data found for **{bvt_batter}** vs **{bvt_team_data.get('name', bvt_team_code)}**.")
    elif bvt_batter or bvt_team_label:
        st.info("Select both a batter and a team to view the breakdown.")


# ═══════════════════════════════════════════════════════════════════════════════
#  PAGE: All Milestones
# ═══════════════════════════════════════════════════════════════════════════════

elif page == "📊 All Milestones":
    st.markdown('<div class="section-header">📊 Milestones Approaching in IPL 2026 (CricSheet Career Data)</div>', unsafe_allow_html=True)

    team_filter = st.selectbox(
        "Filter by Team",
        ["All Teams"] + [f"{v['short']} — {v['name']}" for v in TEAMS.values()],
        key="milestone_team_filter",
    )

    code = None
    if team_filter != "All Teams":
        code = team_filter.split(" — ")[0]

    ms_data = build_milestones(code)

    def _render_ms_card(ms):
        logo = get_logo_svg(ms["team"], 40) if ms["team"] else ""
        st.markdown(f"""
        <div class="milestone-card">
            <div class="milestone-icon">{ms['icon']}</div>
            <div class="milestone-body">
                <h4>{logo} <span class="player-name">{ms['player']}</span> ({ms['team']}) — {ms['milestone']}</h4>
                <span class="needed-badge">NEEDS: {ms['needed']}</span>
                <p><strong>Current:</strong> {ms['current']} • {ms['detail']}</p>
            </div>
        </div>
        """, unsafe_allow_html=True)

    if ms_data["imminent"]:
        st.markdown(
            "<p style='color:#10b981; font-size:0.85rem; font-weight:700;'>"
            "🔥 IMMINENT — Runs: ≤50 away from a 500-multiple &nbsp;|&nbsp; Wickets: ≤5 away from a 50-multiple</p>",
            unsafe_allow_html=True,
        )
        for ms in ms_data["imminent"]:
            _render_ms_card(ms)
    else:
        st.info("No imminent milestones right now. Check the watchlist below — these will trigger as the season progresses.")

    if ms_data["watchlist"]:
        st.markdown('<div class="section-header">👀 Watchlist — Approaching This Season</div>', unsafe_allow_html=True)
        st.markdown(
            "<p style='color:#94a3b8; font-size:0.8rem;'>"
            "Runs: ≤200 away from next 500-multiple &nbsp;|&nbsp; Wickets: ≤20 away from next 50-multiple</p>",
            unsafe_allow_html=True,
        )
        for ms in ms_data["watchlist"]:
            _render_ms_card(ms)

    # Top matchups
    st.markdown('<div class="section-header">⚡ Top Batter vs Bowler Battles (All-Time IPL)</div>', unsafe_allow_html=True)

    top_mu = get_top_matchups(min_balls=30, top_n=15)
    for mu in top_mu:
        bt_color = TEAMS.get(mu["batter_team"], {}).get("primary_color", "#e2e8f0")
        bw_color = TEAMS.get(mu["bowler_team"], {}).get("primary_color", "#e2e8f0")
        bl = get_logo_svg(mu["batter_team"], 25)
        wl = get_logo_svg(mu["bowler_team"], 25)
        avg_display = f"{mu['avg']:.1f}" if mu['avg'] > 0 else "N/A"

        st.markdown(f"""
        <div class="matchup-card">
            <div class="matchup-title">
                {bl} 🏏 <span style="color:{bt_color}">{mu['batter']}</span>
                &nbsp;vs&nbsp;
                🎳 <span style="color:{bw_color}">{mu['bowler']}</span> {wl}
            </div>
        </div>
        """, unsafe_allow_html=True)

        sc1, sc2, sc3, sc4, sc5, sc6 = st.columns(6)
        with sc1:
            st.markdown(render_hud(mu["balls"], "Balls", "", "#94a3b8"), unsafe_allow_html=True)
        with sc2:
            st.markdown(render_hud(mu["runs"], "Runs", "", "#10b981"), unsafe_allow_html=True)
        with sc3:
            st.markdown(render_hud(mu["dismissals"], "Outs", "", "#ef4444"), unsafe_allow_html=True)
        with sc4:
            st.markdown(render_hud(f"{mu['sr']}", "SR", "", "#3b82f6"), unsafe_allow_html=True)
        with sc5:
            st.markdown(render_hud(avg_display, "Avg", "", "#f59e0b"), unsafe_allow_html=True)
        with sc6:
            st.markdown(render_hud(mu["dots"], "Dots", "", "#64748b"), unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
#  PAGE: Venue Explorer
# ═══════════════════════════════════════════════════════════════════════════════

elif page == "🏟 Venue Explorer":
    st.markdown('<div class="section-header">🏟 IPL Venue Explorer (CricSheet Historical Data)</div>', unsafe_allow_html=True)

    all_venues = build_venue_stats()
    # Sort by match count descending
    sorted_venues = sorted(all_venues.keys(), key=lambda v: all_venues[v]["matches"], reverse=True)

    selected_venue = st.selectbox("Select Venue", sorted_venues, key="venue_explorer_select")
    vd = all_venues[selected_venue]

    vc1, vc2, vc3, vc4 = st.columns(4)
    with vc1:
        st.markdown(render_hud(vd["matches"], "IPL Matches", "At this venue"), unsafe_allow_html=True)
    with vc2:
        st.markdown(render_hud(f"{vd['bat_first_pct']}%", "Bat First Win %", f"{vd['bat_first_wins']} wins", "#10b981"), unsafe_allow_html=True)
    with vc3:
        st.markdown(render_hud(f"{vd['bat_second_pct']}%", "Chase Win %", f"{vd['bat_second_wins']} wins", "#3b82f6"), unsafe_allow_html=True)
    with vc4:
        st.markdown(render_hud(vd["avg_1st_innings"], "Avg 1st Inn", "", "#f59e0b"), unsafe_allow_html=True)

    st.markdown(f"""
    <div class="venue-card" style="margin-top:1rem;">
        <div class="venue-name">📍 {selected_venue}</div>
        <div style="display:flex; height:18px; border-radius:9px; overflow:hidden; margin:1rem 0;">
            <div style="width:{vd['bat_first_pct']}%; background: linear-gradient(90deg, #10b981, #059669);"></div>
            <div style="width:{vd['bat_second_pct']}%; background: linear-gradient(90deg, #3b82f6, #2563eb);"></div>
        </div>
        <div style="display:flex; justify-content:space-between; font-size:0.85rem; color:#94a3b8;">
            <span>🟢 Bat First: {vd['bat_first_pct']}% ({vd['bat_first_wins']}W)</span>
            <span>🔵 Chase: {vd['bat_second_pct']}% ({vd['bat_second_wins']}W)</span>
        </div>
        <div style="margin-top:0.8rem; font-size:0.82rem; color:#e2e8f0;">
            <strong>Nature:</strong> {vd['nature']} &nbsp;|&nbsp;
            <strong>Avg 2nd Inn:</strong> {vd['avg_2nd_innings']}
        </div>
    </div>
    """, unsafe_allow_html=True)

    if vd["bat_first_pct"] > 53:
        st.success(f"**Verdict:** This venue favors **defending** ({vd['bat_first_pct']}% bat-first wins). Teams should consider batting first.")
    elif vd["bat_second_pct"] > 53:
        st.info(f"**Verdict:** This venue favors **chasing** ({vd['bat_second_pct']}% chase wins). Dew and conditions support the chasing team.")
    else:
        st.warning("**Verdict:** This is a **balanced venue** with no significant advantage.")

    # Upcoming matches at this venue
    st.markdown('<div class="section-header">📅 Upcoming Matches at This Venue</div>', unsafe_allow_html=True)

    venue_matches = [m for m in get_upcoming_matches()
                     if selected_venue.split(",")[0].lower() in m["venue"].lower()]
    if venue_matches:
        for m in venue_matches:
            t1, t2 = m["team1"], m["team2"]
            l1 = get_logo_svg(t1, 35) if t1 != "TBD" else ""
            l2 = get_logo_svg(t2, 35) if t2 != "TBD" else ""
            st.markdown(f"""
            <div class="match-card" style="padding:1rem;">
                <div style="display:flex; align-items:center; justify-content:center; gap:0.8rem;">
                    {l1} <strong>{t1}</strong>
                    <span style="color:#FFD700; font-weight:900;">VS</span>
                    <strong>{t2}</strong> {l2}
                    <span style="color:#64748b; font-size:0.78rem; margin-left:1rem;">
                        {format_match_date(m['date'])} • Match {m['match']}
                    </span>
                </div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No upcoming matches scheduled at this venue.")
