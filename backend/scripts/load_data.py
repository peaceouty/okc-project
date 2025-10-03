#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Load raw JSON data into PostgreSQL database.
Idempotent - safe to run multiple times without duplicating data.
"""
import json
import os
import sys
import django

# Setup Django environment
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.settings')
django.setup()

from app.dbmodels.models import Team, Player, Game, Shot, Pass, Turnover


def load_data():
    """Load JSON files into database, clearing existing data first"""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    raw_data_dir = os.path.join(os.path.dirname(script_dir), 'raw_data')

    # Clear existing data to ensure idempotency
    print("Clearing existing data...")
    Shot.objects.all().delete()
    Pass.objects.all().delete()
    Turnover.objects.all().delete()
    Player.objects.all().delete()
    Game.objects.all().delete()
    Team.objects.all().delete()

    # Load teams
    print("Loading teams...")
    with open(os.path.join(raw_data_dir, 'teams.json'), 'r') as f:
        teams_data = json.load(f)
    for team_data in teams_data:
        Team.objects.create(
            team_id=team_data['team_id'],
            name=team_data['name']
        )
    print(f"Loaded {len(teams_data)} teams")

    # Load games
    print("Loading games...")
    with open(os.path.join(raw_data_dir, 'games.json'), 'r') as f:
        games_data = json.load(f)
    for game_data in games_data:
        Game.objects.create(
            game_id=game_data['id'],
            game_date=game_data['date']
        )
    print(f"Loaded {len(games_data)} games")

    # Load players and their stats
    print("Loading players and stats...")
    with open(os.path.join(raw_data_dir, 'players.json'), 'r') as f:
        players_data = json.load(f)

    shot_count = 0
    pass_count = 0
    turnover_count = 0

    for player_data in players_data:
        # Create player
        player = Player.objects.create(
            player_id=player_data['player_id'],
            name=player_data['name'],
            team_id=player_data['team_id']
        )

        # Load shots
        for shot_data in player_data['shots']:
            Shot.objects.create(
                shot_id=shot_data['id'],
                player=player,
                game_id=shot_data['game_id'],
                points=shot_data['points'],
                shooting_foul_drawn=shot_data['shooting_foul_drawn'],
                shot_loc_x=shot_data['shot_loc_x'],
                shot_loc_y=shot_data['shot_loc_y'],
                action_type=shot_data['action_type']
            )
            shot_count += 1

        # Load passes
        for pass_data in player_data['passes']:
            Pass.objects.create(
                pass_id=pass_data['id'],
                player=player,
                game_id=pass_data['game_id'],
                completed_pass=pass_data['completed_pass'],
                potential_assist=pass_data['potential_assist'],
                turnover=pass_data['turnover'],
                ball_start_loc_x=pass_data['ball_start_loc_x'],
                ball_start_loc_y=pass_data['ball_start_loc_y'],
                ball_end_loc_x=pass_data['ball_end_loc_x'],
                ball_end_loc_y=pass_data['ball_end_loc_y'],
                action_type=pass_data['action_type']
            )
            pass_count += 1

        # Load turnovers
        for turnover_data in player_data['turnovers']:
            Turnover.objects.create(
                turnover_id=turnover_data['id'],
                player=player,
                game_id=turnover_data['game_id'],
                tov_loc_x=turnover_data['tov_loc_x'],
                tov_loc_y=turnover_data['tov_loc_y'],
                action_type=turnover_data['action_type']
            )
            turnover_count += 1

    print(f"Loaded {len(players_data)} players")
    print(f"Loaded {shot_count} shots")
    print(f"Loaded {pass_count} passes")
    print(f"Loaded {turnover_count} turnovers")
    print("Data loading complete!")


if __name__ == '__main__':
    load_data()
