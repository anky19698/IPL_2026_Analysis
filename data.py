"""
IPL 2026 Static Data — Schedule, Team Metadata & 2026 Squads.
All historical stats (H2H, venue, matchups, milestones) are built dynamically
from CricSheet ball-by-ball data via data_builder.py.
"""
from datetime import datetime, date

# ─── Team Metadata ────────────────────────────────────────────────────────────
# squad_2026: CricSheet-format player names for filtering matchups.
# Verified from CricSheet 2026 season data + official squad announcements.

TEAMS = {
    "CSK": {
        "name": "Chennai Super Kings",
        "short": "CSK",
        "captain": "Ruturaj Gaikwad",
        "coach": "Stephen Fleming",
        "home_ground": "M.A. Chidambaram Stadium, Chennai",
        "primary_color": "#FFCB05",
        "secondary_color": "#0081E9",
        "group": "A",
        "key_players": ["Ruturaj Gaikwad", "MS Dhoni", "Sanju Samson", "Shivam Dube", "Khaleel Ahmed"],
        "squad_2026": {
            "RD Gaikwad", "MS Dhoni", "SV Samson", "S Dube", "A Mhatre",
            "SN Khan", "Kartik Sharma", "A Kamboj", "J Overton", "D Brevis",
            "MW Short", "KK Ahmed", "Noor Ahmad", "MJ Henry", "Rahul Chahar",
            "S Gopal", "Gurjapneet Singh", "Mukesh Choudhary", "Prashant Veer",
            "Aman Khan", "R Ghosh", "N Ellis", "A Hosein", "Z Foulkes",
        },
    },
    "MI": {
        "name": "Mumbai Indians",
        "short": "MI",
        "captain": "Hardik Pandya",
        "coach": "Mark Boucher",
        "home_ground": "Wankhede Stadium, Mumbai",
        "primary_color": "#004BA0",
        "secondary_color": "#D1AB3E",
        "group": "B",
        "key_players": ["Hardik Pandya", "Rohit Sharma", "Jasprit Bumrah", "Suryakumar Yadav", "Tilak Varma"],
        "squad_2026": {
            "HH Pandya", "RG Sharma", "SA Yadav", "Tilak Varma", "JJ Bumrah",
            "RD Rickelton", "Naman Dhir", "SN Thakur", "M Markande", "TA Boult",
            "AM Ghazanfar", "WG Jacks", "Q de Kock", "DL Chahar", "R Minz",
            "C Bosch", "SE Rutherford", "MJ Santner", "Raj Bawa", "D Malewar",
            "Raghu Sharma", "Ashwani Kumar", "M Izhar", "M Rawat",
        },
    },
    "RCB": {
        "name": "Royal Challengers Bengaluru",
        "short": "RCB",
        "captain": "Rajat Patidar",
        "coach": "Andy Flower",
        "home_ground": "M. Chinnaswamy Stadium, Bengaluru",
        "primary_color": "#EC1C24",
        "secondary_color": "#2B2A29",
        "group": "A",
        "key_players": ["Virat Kohli", "Rajat Patidar", "Phil Salt", "Bhuvneshwar Kumar", "Krunal Pandya"],
        "squad_2026": {
            "V Kohli", "RM Patidar", "D Padikkal", "PD Salt", "B Kumar",
            "KH Pandya", "VR Iyer", "JM Sharma", "Suyash Sharma", "S Singh",
            "Abhinandan Singh", "V Ostwal", "R Salam", "JA Duffy", "TH David",
            "R Shepherd", "J Bethell", "S Deswal", "K Chouhan", "V Malhotra",
            "M Yadav",
        },
    },
    "KKR": {
        "name": "Kolkata Knight Riders",
        "short": "KKR",
        "captain": "Ajinkya Rahane",
        "coach": "Chandrakant Pandit",
        "home_ground": "Eden Gardens, Kolkata",
        "primary_color": "#3A225D",
        "secondary_color": "#D4A843",
        "group": "A",
        "key_players": ["Ajinkya Rahane", "Sunil Narine", "Cameron Green", "Rinku Singh", "Varun Chakravarthy"],
        "squad_2026": {
            "AM Rahane", "SP Narine", "C Green", "RK Singh", "CV Varun",
            "A Raghuvanshi", "FH Allen", "Kartik Tyagi", "Ramandeep Singh",
            "AS Roy", "B Muzarabani", "VG Arora", "MK Pandey", "R Tripathi",
            "RR Powell", "R Ravindra", "T Seifert", "M Pathirana", "U Malik",
            "D Kamra", "S Ranjan", "S Dubey", "N Saini", "P Solanki",
        },
    },
    "SRH": {
        "name": "Sunrisers Hyderabad",
        "short": "SRH",
        "captain": "Pat Cummins",
        "coach": "Daniel Vettori",
        "home_ground": "Rajiv Gandhi Intl. Stadium, Hyderabad",
        "primary_color": "#FF822A",
        "secondary_color": "#000000",
        "group": "B",
        "key_players": ["Pat Cummins", "Heinrich Klaasen", "Travis Head", "Abhishek Sharma", "Ishan Kishan"],
        "squad_2026": {
            "PJ Cummins", "H Klaasen", "TM Head", "Abhishek Sharma", "Ishan Kishan",
            "HV Patel", "Nithish Kumar Reddy", "L Livingstone", "JD Unadkat",
            "E Malinga", "S Arora", "Aniket Verma", "DA Payne", "Harsh Dubey",
            "Shivang Kumar", "B Carse", "J Edwards", "K Mendis", "S Mavi",
            "Z Ansari", "K Fuletra", "O Tarmale", "A Kumar", "S Hussain", "P Hinge",
        },
    },
    "DC": {
        "name": "Delhi Capitals",
        "short": "DC",
        "captain": "Axar Patel",
        "coach": "Ricky Ponting",
        "home_ground": "Arun Jaitley Stadium, Delhi",
        "primary_color": "#17479E",
        "secondary_color": "#EF1B23",
        "group": "B",
        "key_players": ["Axar Patel", "Kuldeep Yadav", "KL Rahul", "Mitchell Starc", "Tristan Stubbs"],
        "squad_2026": {
            "AR Patel", "KL Rahul", "Kuldeep Yadav", "MA Starc", "T Stubbs",
            "N Rana", "P Nissanka", "L Ngidi", "Mukesh Kumar", "T Natarajan",
            "Sameer Rizvi", "V Nigam", "P Shaw", "K Nair", "A Sharma",
            "S Parakh", "A Porel", "A Nabi", "M Tiwari", "T Vijay", "A Mandal",
            "D Chameera", "D Miller", "K Jamieson",
        },
    },
    "PBKS": {
        "name": "Punjab Kings",
        "short": "PBKS",
        "captain": "Shreyas Iyer",
        "coach": "Trevor Bayliss",
        "home_ground": "New PCA Stadium, Mullanpur",
        "primary_color": "#DD1F2D",
        "secondary_color": "#A7A9AC",
        "group": "A",
        "key_players": ["Shreyas Iyer", "Arshdeep Singh", "Yuzvendra Chahal", "Marco Jansen", "Marcus Stoinis"],
        "squad_2026": {
            "SS Iyer", "Arshdeep Singh", "YS Chahal", "M Jansen", "MP Stoinis",
            "P Simran Singh", "N Wadhera", "Priyansh Arya", "Shashank Singh",
            "Vijaykumar Vyshak", "XC Bartlett", "C Connolly", "H Brar",
            "Musheer Khan", "S Shedge", "P Dubey", "V Nishad", "Y Thakur",
            "A Omarzai", "B Dwarshuis", "M Owen", "L Ferguson", "H Singh", "V Vishnu",
        },
    },
    "RR": {
        "name": "Rajasthan Royals",
        "short": "RR",
        "captain": "Riyan Parag",
        "coach": "Kumar Sangakkara",
        "home_ground": "Sawai Mansingh Stadium, Jaipur",
        "primary_color": "#EA1A85",
        "secondary_color": "#254AA5",
        "group": "A",
        "key_players": ["Riyan Parag", "Yashasvi Jaiswal", "Ravindra Jadeja", "Jofra Archer", "Shimron Hetmyer"],
        "squad_2026": {
            "R Parag", "YBK Jaiswal", "RA Jadeja", "JC Archer", "SO Hetmyer",
            "Dhruv Jurel", "V Suryavanshi", "Sandeep Sharma", "Ravi Bishnoi",
            "N Burger", "Brijesh Sharma", "S Dubey", "T Deshpande", "A Rao",
            "R Singh", "Y Punja", "V Puthur", "S Mishra", "K Sen",
            "L Pretorius", "D Ferreira", "K Maphaka", "A Milne", "D Shanaka",
        },
    },
    "LSG": {
        "name": "Lucknow Super Giants",
        "short": "LSG",
        "captain": "Rishabh Pant",
        "coach": "Justin Langer",
        "home_ground": "Ekana Cricket Stadium, Lucknow",
        "primary_color": "#A72056",
        "secondary_color": "#FFCC00",
        "group": "B",
        "key_players": ["Rishabh Pant", "Nicholas Pooran", "Mitchell Marsh", "Avesh Khan", "Mayank Yadav"],
        "squad_2026": {
            "RR Pant", "N Pooran", "MR Marsh", "AK Markram", "A Nortje",
            "A Badoni", "Abdul Samad", "Shahbaz Ahmed", "Mohammed Shami",
            "Mohsin Khan", "Avesh Khan", "Prince Yadav", "MD Choudhary",
            "H Singh", "A Raghuwanshi", "A Kulkarni", "D Rathi", "M Siddharth",
            "A Singh", "Mayank Yadav", "N Tiwari", "M Breetzke", "J Inglis",
            "W Hasaranga", "A Tendulkar",
        },
    },
    "GT": {
        "name": "Gujarat Titans",
        "short": "GT",
        "captain": "Shubman Gill",
        "coach": "Ashish Nehra",
        "home_ground": "Narendra Modi Stadium, Ahmedabad",
        "primary_color": "#1C1C1C",
        "secondary_color": "#0B4973",
        "group": "B",
        "key_players": ["Shubman Gill", "Rashid Khan", "Jos Buttler", "Kagiso Rabada", "Sai Sudharsan"],
        "squad_2026": {
            "Shubman Gill", "B Sai Sudharsan", "Rashid Khan", "K Rabada",
            "JC Buttler", "GD Phillips", "Washington Sundar", "R Tewatia",
            "Mohammed Siraj", "M Prasidh Krishna", "M Shahrukh Khan", "Ashok Sharma",
            "A Rawat", "K Kushagra", "M Suthar", "N Sindhu", "J Yadav",
            "A Khan", "R Sai Kishore", "G Brar", "I Sharma", "L Wood",
            "T Banton", "J Holder", "K Khejroliya",
        },
    },
}


# ─── Helper to check if a CricSheet player name is in a team's 2026 squad ────

def is_in_squad(player_name: str, team_code: str) -> bool:
    """Check if a CricSheet player name matches any name in the team's 2026 squad."""
    squad = TEAMS.get(team_code, {}).get("squad_2026", set())
    if player_name in squad:
        return True
    # Fuzzy: match by last name if unambiguous
    player_last = player_name.split()[-1] if player_name else ""
    matches = [s for s in squad if s.split()[-1] == player_last]
    return len(matches) == 1


def get_squad_names(team_code: str) -> set:
    """Return the set of CricSheet player names for a team's 2026 squad."""
    return TEAMS.get(team_code, {}).get("squad_2026", set())

# ─── IPL 2026 Full Schedule (70 League Matches + Playoffs) ────────────────────
# Sources: Wisden, iplt20.com, CNBC TV18, BBC Sport

SCHEDULE = [
    # Phase 1: Matches 1-20 (Mar 28 – Apr 12)
    {"match": 1,  "date": "2026-03-28", "team1": "RCB", "team2": "SRH", "venue": "M. Chinnaswamy Stadium, Bengaluru", "time": "19:30"},
    {"match": 2,  "date": "2026-03-29", "team1": "MI",  "team2": "KKR", "venue": "Wankhede Stadium, Mumbai", "time": "19:30"},
    {"match": 3,  "date": "2026-03-30", "team1": "RR",  "team2": "CSK", "venue": "ACA Stadium, Guwahati", "time": "19:30"},
    {"match": 4,  "date": "2026-03-31", "team1": "PBKS","team2": "GT",  "venue": "New PCA Stadium, Mullanpur", "time": "19:30"},
    {"match": 5,  "date": "2026-04-01", "team1": "LSG", "team2": "DC",  "venue": "Ekana Cricket Stadium, Lucknow", "time": "19:30"},
    {"match": 6,  "date": "2026-04-02", "team1": "KKR", "team2": "SRH", "venue": "Eden Gardens, Kolkata", "time": "19:30"},
    {"match": 7,  "date": "2026-04-03", "team1": "CSK", "team2": "PBKS","venue": "M.A. Chidambaram Stadium, Chennai", "time": "19:30"},
    {"match": 8,  "date": "2026-04-04", "team1": "DC",  "team2": "MI",  "venue": "Arun Jaitley Stadium, Delhi", "time": "15:30"},
    {"match": 9,  "date": "2026-04-04", "team1": "GT",  "team2": "RR",  "venue": "Narendra Modi Stadium, Ahmedabad", "time": "19:30"},
    {"match": 10, "date": "2026-04-05", "team1": "SRH", "team2": "LSG", "venue": "Rajiv Gandhi Intl. Stadium, Hyderabad", "time": "15:30"},
    {"match": 11, "date": "2026-04-05", "team1": "RCB", "team2": "CSK", "venue": "M. Chinnaswamy Stadium, Bengaluru", "time": "19:30"},
    {"match": 12, "date": "2026-04-06", "team1": "KKR", "team2": "PBKS","venue": "Eden Gardens, Kolkata", "time": "19:30"},
    {"match": 13, "date": "2026-04-07", "team1": "RR",  "team2": "MI",  "venue": "ACA Stadium, Guwahati", "time": "19:30"},
    {"match": 14, "date": "2026-04-08", "team1": "DC",  "team2": "GT",  "venue": "Arun Jaitley Stadium, Delhi", "time": "19:30"},
    {"match": 15, "date": "2026-04-09", "team1": "KKR", "team2": "LSG", "venue": "Eden Gardens, Kolkata", "time": "19:30"},
    {"match": 16, "date": "2026-04-10", "team1": "RR",  "team2": "RCB", "venue": "ACA Stadium, Guwahati", "time": "19:30"},
    {"match": 17, "date": "2026-04-11", "team1": "PBKS","team2": "SRH", "venue": "New PCA Stadium, Mullanpur", "time": "15:30"},
    {"match": 18, "date": "2026-04-11", "team1": "CSK", "team2": "DC",  "venue": "M.A. Chidambaram Stadium, Chennai", "time": "19:30"},
    {"match": 19, "date": "2026-04-12", "team1": "LSG", "team2": "GT",  "venue": "Ekana Cricket Stadium, Lucknow", "time": "15:30"},
    {"match": 20, "date": "2026-04-12", "team1": "MI",  "team2": "RCB", "venue": "Wankhede Stadium, Mumbai", "time": "19:30"},
    # Phase 2: Matches 21-40 (Apr 13 – Apr 27)
    {"match": 21, "date": "2026-04-13", "team1": "SRH", "team2": "RR",  "venue": "Rajiv Gandhi Intl. Stadium, Hyderabad", "time": "19:30"},
    {"match": 22, "date": "2026-04-14", "team1": "DC",  "team2": "LSG", "venue": "Arun Jaitley Stadium, Delhi", "time": "19:30"},
    {"match": 23, "date": "2026-04-15", "team1": "GT",  "team2": "KKR", "venue": "Narendra Modi Stadium, Ahmedabad", "time": "19:30"},
    {"match": 24, "date": "2026-04-16", "team1": "MI",  "team2": "PBKS","venue": "Wankhede Stadium, Mumbai", "time": "19:30"},
    {"match": 25, "date": "2026-04-17", "team1": "CSK", "team2": "RCB", "venue": "M.A. Chidambaram Stadium, Chennai", "time": "19:30"},
    {"match": 26, "date": "2026-04-18", "team1": "RR",  "team2": "GT",  "venue": "Sawai Mansingh Stadium, Jaipur", "time": "19:30"},
    {"match": 27, "date": "2026-04-19", "team1": "LSG", "team2": "SRH", "venue": "Ekana Cricket Stadium, Lucknow", "time": "15:30"},
    {"match": 28, "date": "2026-04-19", "team1": "KKR", "team2": "MI",  "venue": "Eden Gardens, Kolkata", "time": "19:30"},
    {"match": 29, "date": "2026-04-20", "team1": "DC",  "team2": "CSK", "venue": "Arun Jaitley Stadium, Delhi", "time": "19:30"},
    {"match": 30, "date": "2026-04-20", "team1": "PBKS","team2": "RCB", "venue": "New PCA Stadium, Mullanpur", "time": "19:30"},
    {"match": 31, "date": "2026-04-21", "team1": "SRH", "team2": "GT",  "venue": "Rajiv Gandhi Intl. Stadium, Hyderabad", "time": "19:30"},
    {"match": 32, "date": "2026-04-22", "team1": "MI",  "team2": "CSK", "venue": "Wankhede Stadium, Mumbai", "time": "15:30"},
    {"match": 33, "date": "2026-04-22", "team1": "RR",  "team2": "KKR", "venue": "Sawai Mansingh Stadium, Jaipur", "time": "19:30"},
    {"match": 34, "date": "2026-04-23", "team1": "LSG", "team2": "PBKS","venue": "Ekana Cricket Stadium, Lucknow", "time": "19:30"},
    {"match": 35, "date": "2026-04-24", "team1": "RCB", "team2": "DC",  "venue": "M. Chinnaswamy Stadium, Bengaluru", "time": "19:30"},
    {"match": 36, "date": "2026-04-25", "team1": "GT",  "team2": "SRH", "venue": "Narendra Modi Stadium, Ahmedabad", "time": "19:30"},
    {"match": 37, "date": "2026-04-26", "team1": "CSK", "team2": "RR",  "venue": "M.A. Chidambaram Stadium, Chennai", "time": "15:30"},
    {"match": 38, "date": "2026-04-26", "team1": "KKR", "team2": "LSG", "venue": "Eden Gardens, Kolkata", "time": "19:30"},
    {"match": 39, "date": "2026-04-27", "team1": "MI",  "team2": "DC",  "venue": "Wankhede Stadium, Mumbai", "time": "19:30"},
    {"match": 40, "date": "2026-04-27", "team1": "PBKS","team2": "SRH", "venue": "New PCA Stadium, Mullanpur", "time": "19:30"},
    # Phase 2 continued: Matches 41-60 (Apr 28 – May 16)
    {"match": 41, "date": "2026-04-29", "team1": "MI",  "team2": "SRH", "venue": "Wankhede Stadium, Mumbai", "time": "19:30"},
    {"match": 42, "date": "2026-04-30", "team1": "GT",  "team2": "RCB", "venue": "Narendra Modi Stadium, Ahmedabad", "time": "19:30"},
    {"match": 43, "date": "2026-05-01", "team1": "RR",  "team2": "DC",  "venue": "Sawai Mansingh Stadium, Jaipur", "time": "19:30"},
    {"match": 44, "date": "2026-05-02", "team1": "CSK", "team2": "MI",  "venue": "M.A. Chidambaram Stadium, Chennai", "time": "19:30"},
    {"match": 45, "date": "2026-05-03", "team1": "SRH", "team2": "KKR", "venue": "Rajiv Gandhi Intl. Stadium, Hyderabad", "time": "15:30"},
    {"match": 46, "date": "2026-05-03", "team1": "GT",  "team2": "PBKS","venue": "Narendra Modi Stadium, Ahmedabad", "time": "19:30"},
    {"match": 47, "date": "2026-05-04", "team1": "MI",  "team2": "LSG", "venue": "Wankhede Stadium, Mumbai", "time": "19:30"},
    {"match": 48, "date": "2026-05-05", "team1": "DC",  "team2": "CSK", "venue": "Arun Jaitley Stadium, Delhi", "time": "19:30"},
    {"match": 49, "date": "2026-05-06", "team1": "SRH", "team2": "PBKS","venue": "Rajiv Gandhi Intl. Stadium, Hyderabad", "time": "19:30"},
    {"match": 50, "date": "2026-05-07", "team1": "LSG", "team2": "RCB", "venue": "Ekana Cricket Stadium, Lucknow", "time": "19:30"},
    {"match": 51, "date": "2026-05-08", "team1": "DC",  "team2": "KKR", "venue": "Arun Jaitley Stadium, Delhi", "time": "19:30"},
    {"match": 52, "date": "2026-05-09", "team1": "RR",  "team2": "GT",  "venue": "Sawai Mansingh Stadium, Jaipur", "time": "19:30"},
    {"match": 53, "date": "2026-05-10", "team1": "CSK", "team2": "LSG", "venue": "M.A. Chidambaram Stadium, Chennai", "time": "15:30"},
    {"match": 54, "date": "2026-05-10", "team1": "RCB", "team2": "MI",  "venue": "Shaheed Veer Narayan Singh Stadium, Raipur", "time": "19:30"},
    {"match": 55, "date": "2026-05-11", "team1": "PBKS","team2": "DC",  "venue": "HPCA Stadium, Dharamsala", "time": "19:30"},
    {"match": 56, "date": "2026-05-12", "team1": "GT",  "team2": "SRH", "venue": "Narendra Modi Stadium, Ahmedabad", "time": "19:30"},
    {"match": 57, "date": "2026-05-13", "team1": "RCB", "team2": "KKR", "venue": "Shaheed Veer Narayan Singh Stadium, Raipur", "time": "19:30"},
    {"match": 58, "date": "2026-05-14", "team1": "PBKS","team2": "MI",  "venue": "HPCA Stadium, Dharamsala", "time": "19:30"},
    {"match": 59, "date": "2026-05-15", "team1": "LSG", "team2": "CSK", "venue": "Ekana Cricket Stadium, Lucknow", "time": "19:30"},
    {"match": 60, "date": "2026-05-16", "team1": "KKR", "team2": "GT",  "venue": "Eden Gardens, Kolkata", "time": "19:30"},
    # Final stretch: Matches 61-70 (May 17 – May 24)
    {"match": 61, "date": "2026-05-17", "team1": "DC",  "team2": "PBKS","venue": "Arun Jaitley Stadium, Delhi", "time": "19:30"},
    {"match": 62, "date": "2026-05-17", "team1": "CSK", "team2": "RR",  "venue": "M.A. Chidambaram Stadium, Chennai", "time": "19:30"},
    {"match": 63, "date": "2026-05-18", "team1": "LSG", "team2": "MI",  "venue": "Ekana Cricket Stadium, Lucknow", "time": "19:30"},
    {"match": 64, "date": "2026-05-18", "team1": "RCB", "team2": "SRH", "venue": "M. Chinnaswamy Stadium, Bengaluru", "time": "19:30"},
    {"match": 65, "date": "2026-05-19", "team1": "GT",  "team2": "DC",  "venue": "Narendra Modi Stadium, Ahmedabad", "time": "19:30"},
    {"match": 66, "date": "2026-05-19", "team1": "KKR", "team2": "PBKS","venue": "Eden Gardens, Kolkata", "time": "19:30"},
    {"match": 67, "date": "2026-05-20", "team1": "CSK", "team2": "RCB", "venue": "M.A. Chidambaram Stadium, Chennai", "time": "19:30"},
    {"match": 68, "date": "2026-05-20", "team1": "RR",  "team2": "LSG", "venue": "Sawai Mansingh Stadium, Jaipur", "time": "19:30"},
    {"match": 69, "date": "2026-05-21", "team1": "MI",  "team2": "GT",  "venue": "Wankhede Stadium, Mumbai", "time": "19:30"},
    {"match": 70, "date": "2026-05-24", "team1": "DC",  "team2": "KKR", "venue": "Arun Jaitley Stadium, Delhi", "time": "19:30"},
    # Playoffs
    {"match": 71, "date": "2026-05-27", "team1": "TBD", "team2": "TBD", "venue": "TBD", "time": "19:30", "stage": "Qualifier 1"},
    {"match": 72, "date": "2026-05-28", "team1": "TBD", "team2": "TBD", "venue": "TBD", "time": "19:30", "stage": "Eliminator"},
    {"match": 73, "date": "2026-05-30", "team1": "TBD", "team2": "TBD", "venue": "TBD", "time": "19:30", "stage": "Qualifier 2"},
    {"match": 74, "date": "2026-05-31", "team1": "TBD", "team2": "TBD", "venue": "TBD", "time": "19:30", "stage": "Final"},
]


def get_upcoming_matches(from_date=None):
    if from_date is None:
        from_date = date.today()
    return [m for m in SCHEDULE
            if datetime.strptime(m["date"], "%Y-%m-%d").date() >= from_date]


def get_matches_for_team(team_code: str):
    return [m for m in SCHEDULE
            if m["team1"] == team_code or m["team2"] == team_code]
