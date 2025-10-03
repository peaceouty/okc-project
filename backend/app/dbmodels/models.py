# -*- coding: utf-8 -*-
"""Contains models related to stats"""
from django.db import models


class Team(models.Model):
    team_id = models.IntegerField(primary_key=True)
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        db_table = 'app"."teams'


class Player(models.Model):
    player_id = models.IntegerField(primary_key=True)
    name = models.CharField(max_length=100)
    team = models.ForeignKey(Team, on_delete=models.CASCADE, db_column='team_id')

    class Meta:
        db_table = 'app"."players'


class Game(models.Model):
    game_id = models.IntegerField(primary_key=True)
    game_date = models.DateField()

    class Meta:
        db_table = 'app"."games'


class Shot(models.Model):
    shot_id = models.IntegerField(primary_key=True)
    player = models.ForeignKey(Player, on_delete=models.CASCADE, db_column='player_id')
    game = models.ForeignKey(Game, on_delete=models.CASCADE, db_column='game_id')
    points = models.SmallIntegerField()
    shooting_foul_drawn = models.BooleanField()
    shot_loc_x = models.DecimalField(max_digits=6, decimal_places=2)
    shot_loc_y = models.DecimalField(max_digits=6, decimal_places=2)
    action_type = models.CharField(max_length=50)

    class Meta:
        db_table = 'app"."shots'
        indexes = [
            models.Index(fields=['player', 'game']),
        ]


class Pass(models.Model):
    pass_id = models.IntegerField(primary_key=True)
    player = models.ForeignKey(Player, on_delete=models.CASCADE, db_column='player_id')
    game = models.ForeignKey(Game, on_delete=models.CASCADE, db_column='game_id')
    completed_pass = models.BooleanField()
    potential_assist = models.BooleanField()
    turnover = models.BooleanField()
    ball_start_loc_x = models.DecimalField(max_digits=6, decimal_places=2)
    ball_start_loc_y = models.DecimalField(max_digits=6, decimal_places=2)
    ball_end_loc_x = models.DecimalField(max_digits=6, decimal_places=2)
    ball_end_loc_y = models.DecimalField(max_digits=6, decimal_places=2)
    action_type = models.CharField(max_length=50)

    class Meta:
        db_table = 'app"."passes'


class Turnover(models.Model):
    turnover_id = models.IntegerField(primary_key=True)
    player = models.ForeignKey(Player, on_delete=models.CASCADE, db_column='player_id')
    game = models.ForeignKey(Game, on_delete=models.CASCADE, db_column='game_id')
    tov_loc_x = models.DecimalField(max_digits=6, decimal_places=2)
    tov_loc_y = models.DecimalField(max_digits=6, decimal_places=2)
    action_type = models.CharField(max_length=50)

    class Meta:
        db_table = 'app"."turnovers'
