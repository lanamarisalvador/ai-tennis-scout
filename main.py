import pandas as pd
import json
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI()

matches = pd.read_csv('atp_matches_2024.csv')

def analyze_recent_form(name):
    name_matches = matches[ 
        (matches['winner_name'] == name)
        |
        (matches['loser_name'] == name)
    ]

    if name_matches.empty:
        print(f"No matches found for {name}.")
        return None

    recent_matches = name_matches.sort_values(
        'tourney_date', ascending=False
    ).head()

    recent_wins = (
        recent_matches['winner_name'] == name
    ).sum()

    recent_losses = (
        recent_matches['loser_name'] == name
    ).sum()

    recent_aces = 0
    recent_double_faults = 0
    recent_svpts = 0
    recent_1stIn = 0
    recent_1stWon = 0
    recent_2ndWon = 0
    recent_bpSaved = 0
    recent_bpFaced = 0

    ace_matches = 0
    double_fault_matches = 0

    recent_win_percentage = None
    average_aces = None
    average_double_faults = None
    first_serve_percentage = None
    first_serve_points_won_percentage = None
    second_serve_points_won_percentage = None
    break_point_save_percentage = None

    print(f"{name} Recent Form - Last 5 Matches:")
    print()

    for index, match in recent_matches.iterrows():
        if match['winner_name'] == name:
            print(f"W vs. {match['loser_name']} - {match['surface']}")

            if pd.notna(match['w_ace']):
                recent_aces += match['w_ace']
                ace_matches += 1

            if pd.notna(match['w_df']):
                recent_double_faults += match['w_df']
                double_fault_matches += 1

            if (
                pd.notna(match['w_svpt'])
                and pd.notna(match['w_1stIn'])
                and pd.notna(match['w_1stWon'])
                and pd.notna(match['w_2ndWon'])
            ):
                recent_svpts += match['w_svpt']
                recent_1stIn += match['w_1stIn']
                recent_1stWon += match['w_1stWon']
                recent_2ndWon += match['w_2ndWon']

            if (
                pd.notna(match['w_bpSaved'])
                and pd.notna(match['w_bpFaced'])
            ):
                recent_bpSaved += match['w_bpSaved']
                recent_bpFaced += match['w_bpFaced']
        else:
            print(f"L vs. {match['winner_name']} - {match['surface']}")

            if pd.notna(match['l_ace']):
                recent_aces += match['l_ace']
                ace_matches += 1

            if pd.notna(match['l_df']):
                recent_double_faults += match['l_df']
                double_fault_matches += 1

            if (
                pd.notna(match['l_svpt'])
                and pd.notna(match['l_1stIn'])
                and pd.notna(match['l_1stWon'])
                and pd.notna(match['l_2ndWon'])
            ):
                recent_svpts += match['l_svpt']
                recent_1stIn += match['l_1stIn']
                recent_1stWon += match['l_1stWon']
                recent_2ndWon += match['l_2ndWon']

            if (
                pd.notna(match['l_bpSaved'])
                and pd.notna(match['l_bpFaced'])
            ):
                recent_bpSaved += match['l_bpSaved']
                recent_bpFaced += match['l_bpFaced']
                    

    if recent_wins + recent_losses > 0:
        recent_win_percentage = recent_wins / (recent_wins + recent_losses) * 100

        print(f"Wins: {recent_wins}")
        print(f"Losses: {recent_losses}")
        print(f"Win Percentage: {recent_win_percentage:.2f}%")
    else:
        print(f"No recent matches found for {name}.")

    if ace_matches > 0:
        average_aces = recent_aces / ace_matches
        print(f"Average Aces: {average_aces:.2f}")
    else:
        print("There isn't any ace data available.")

    if double_fault_matches > 0:
        average_double_faults = recent_double_faults / double_fault_matches
        print(f"Average Double Faults: {average_double_faults:.2f}")
    else:
        print("There isn't any double fault data available.")

    if recent_svpts > 0:
        first_serve_percentage = recent_1stIn / recent_svpts * 100
        print(f"First Serve Percentage: {first_serve_percentage:.2f}%")

    if recent_1stIn > 0:
        first_serve_points_won_percentage = recent_1stWon / recent_1stIn * 100
        print(f"First Serve Points Won: {first_serve_points_won_percentage:.2f}%")

    if recent_svpts - recent_1stIn > 0:
        second_serve_points_won_percentage = recent_2ndWon / (recent_svpts - recent_1stIn) * 100
        print(f"Second Serve Points Won: {second_serve_points_won_percentage:.2f}%")

    if recent_bpFaced > 0:
        break_point_save_percentage = recent_bpSaved / recent_bpFaced * 100
        print(f"Break Point Save Percentage: {break_point_save_percentage:.2f}%")

    stats = {
        "name": name,
        "recent_wins": int(recent_wins),
        "recent_losses": int(recent_losses),
        "recent_win_percentage": recent_win_percentage,
        "average_aces": average_aces,
        "average_double_faults": average_double_faults,
        "first_serve_percentage": first_serve_percentage,
        "first_serve_points_won": first_serve_points_won_percentage,
        "second_serve_points_won": second_serve_points_won_percentage,
        "break_point_save_percentage": break_point_save_percentage
    }
    return stats

def analyze_record(name, surface):
    name_matches = matches[
        (matches['winner_name'] == name)
        |
        (matches['loser_name'] == name)
    ]

    wins = (name_matches['winner_name'] == name).sum()
    losses = (name_matches['loser_name'] == name).sum()

    if wins + losses > 0:
        win_percentage = wins / (wins + losses) * 100
    else:
        win_percentage = None

    surface_matches = name_matches[
        name_matches['surface'] == surface
    ]

    surface_wins = (surface_matches['winner_name'] == name).sum()
    surface_losses = (surface_matches['loser_name'] == name).sum()

    if surface_wins + surface_losses > 0:
        surface_win_percentage = (
            surface_wins / (surface_wins + surface_losses) * 100
        )
    else:
        surface_win_percentage = None

    return {
        "overall": {
            "wins": int(wins),
            "losses": int(losses),
            "win_percentage": win_percentage
        },
        "surface": {
            "name": surface,
            "wins": int(surface_wins),
            "losses": int(surface_losses),
            "win_percentage": surface_win_percentage
        }
    }

player = input("Enter a player: ")
opponent = input("Enter an opponent: ")
surface = input("Enter a surface: ")

print()

player_recent_stats = analyze_recent_form(player)

print()

opponent_recent_stats = analyze_recent_form(opponent)

player_record = analyze_record(player, surface)

opponent_record = analyze_record(opponent, surface)

head_to_head = matches[
    (
        (matches['winner_name'] == player) 
        & 
        (matches['loser_name'] == opponent)
    )
    | 
    (
        (matches['winner_name'] == opponent)
        &
        (matches['loser_name'] == player)
    )
]

player_h2h_wins = (
    head_to_head['winner_name'] == player
).sum()

opponent_h2h_wins = (
    head_to_head['winner_name'] == opponent
).sum()

matchup_data = {
    "player": player,
    "opponent": opponent,
    "surface": surface,
    "player_recent_stats": player_recent_stats,
    "opponent_recent_stats": opponent_recent_stats,
    "player_record": player_record,
    "opponent_record": opponent_record,
    "head_to_head": {
        player: int(player_h2h_wins),
        opponent: int(opponent_h2h_wins)
    }
}

response = client.responses.create(
    model = "gpt-5.6-luna",
    input = f"""
You are an AI tennis scouting assistant.

Use only the statistics provided to you.
Do not invent statistics or information.
The statistics come from the 2024 ATP match dataset.

Create a scouting report for {player} against {opponent} on {surface}.

Discuss:
- recent form
- serving performance
- performance on this surface
- head-to-head results
- strengths and weaknesses supported by the statistics

For every major claim, mention the statistic that supports it.

MATCHUP DATA:
{json.dumps(matchup_data, indent=2)}
"""
)

print("\nAI Scouting Report")
print(response.output_text)
