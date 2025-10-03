from app.dbmodels.models import Player, Shot, Pass, Turnover
from django.db.models import Sum, Count


def get_player_summary_stats(player_id: str):
    """
    Aggregate player stats from database and return summary matching sample format.
    Returns dict with player info, totals, and action-type breakdowns.
    """
    try:
        player = Player.objects.get(player_id=int(player_id))
    except Player.DoesNotExist:
        return None

    # Build summary structure
    summary = {
        'name': player.name,
        'playerID': player.player_id,
    }

    # Get all action types
    action_types = ['pickAndRoll', 'isolation', 'postUp', 'offBallScreen']
    
    # Calculate totals across all action types
    total_stats = {
        'totalShotAttempts': 0,
        'totalPoints': 0,
        'totalPasses': 0,
        'totalPotentialAssists': 0,
        'totalTurnovers': 0,
        'totalPassingTurnovers': 0,
    }

    # Count actions by type for totals
    for action_type in action_types:
        shots = Shot.objects.filter(player=player, action_type=action_type)
        passes = Pass.objects.filter(player=player, action_type=action_type)
        turnovers = Turnover.objects.filter(player=player, action_type=action_type)
        
        total_stats[f'{action_type}Count'] = (
            shots.count() + passes.count() + turnovers.count()
        )

    # Add action type counts to summary
    summary.update(total_stats)

    # Process each action type
    for action_type in action_types:
        action_data = _get_action_stats(player, action_type)
        summary[action_type] = action_data
        
        # Accumulate totals
        total_stats['totalShotAttempts'] += action_data['totalShotAttempts']
        total_stats['totalPoints'] += action_data['totalPoints']
        total_stats['totalPasses'] += action_data['totalPasses']
        total_stats['totalPotentialAssists'] += action_data['totalPotentialAssists']
        total_stats['totalTurnovers'] += action_data['totalTurnovers']
        total_stats['totalPassingTurnovers'] += action_data['totalPassingTurnovers']

    # Update summary with calculated totals
    summary.update({k: v for k, v in total_stats.items() if k.startswith('total')})

    return summary


def _get_action_stats(player, action_type):
    """Get stats for a specific action type"""
    shots = Shot.objects.filter(player=player, action_type=action_type)
    passes = Pass.objects.filter(player=player, action_type=action_type)
    turnovers = Turnover.objects.filter(player=player, action_type=action_type)

    # Aggregate stats
    total_shots = shots.count()
    total_points = shots.aggregate(Sum('points'))['points__sum'] or 0
    total_passes = passes.count()
    potential_assists = passes.filter(potential_assist=True).count()
    total_turnovers = turnovers.count()
    passing_turnovers = passes.filter(turnover=True).count()

    # Format shots data
    shots_data = [
        {'loc': [float(s.shot_loc_x), float(s.shot_loc_y)], 'points': s.points}
        for s in shots.order_by('shot_id')
    ]

    # Format passes data
    passes_data = [
        {
            'startLoc': [float(p.ball_start_loc_x), float(p.ball_start_loc_y)],
            'endLoc': [float(p.ball_end_loc_x), float(p.ball_end_loc_y)],
            'isCompleted': p.completed_pass,
            'isPotentialAssist': p.potential_assist,
            'isTurnover': p.turnover,
        }
        for p in passes.order_by('pass_id')
    ]

    # Format turnovers data
    turnovers_data = [
        {'loc': [float(t.tov_loc_x), float(t.tov_loc_y)]}
        for t in turnovers.order_by('turnover_id')
    ]

    return {
        'totalShotAttempts': total_shots,
        'totalPoints': total_points,
        'totalPasses': total_passes,
        'totalPotentialAssists': potential_assists,
        'totalTurnovers': total_turnovers,
        'totalPassingTurnovers': passing_turnovers,
        'shots': shots_data,
        'passes': passes_data,
        'turnovers': turnovers_data,
    }


def get_ranks(player_id: str, player_summary: dict):
    """
    Calculate player's rank for each stat category against all players.
    Rank 1 = best (highest value).
    """
    # Get all players' totals for ranking
    all_players = Player.objects.all()
    
    rankings = {}
    stat_keys = [
        'totalShotAttempts',
        'totalPoints',
        'totalPasses',
        'totalPotentialAssists',
        'totalTurnovers',
        'totalPassingTurnovers',
        'pickAndRollCount',
        'isolationCount',
        'postUpCount',
        'offBallScreenCount',
    ]

    for stat_key in stat_keys:
        current_value = player_summary.get(stat_key, 0)
        
        # Count how many players have higher value
        rank = 1
        for other_player in all_players:
            if other_player.player_id == int(player_id):
                continue
            
            other_summary = get_player_summary_stats(str(other_player.player_id))
            if other_summary:
                other_value = other_summary.get(stat_key, 0)
                # For turnovers, lower is better, but we still rank high values as rank 1
                if other_value > current_value:
                    rank += 1
        
        rankings[f'{stat_key}Rank'] = rank

    return rankings
