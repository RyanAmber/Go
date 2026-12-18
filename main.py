import json
import csv
import random
from src.board import Board
from src.game import GameUI
from src.Rplayer import Rplayer, WEIGHTS_PATH, weights_path_for
from src.utils import Stone


def _mutate_weights(weights):
    weights = list(weights)
    index = random.randrange(len(weights))
    weights[index] += random.choice((-1, 1))
    return weights


def _save_training_results(black_wins, white_wins):
    team_weights = {
        Stone.BLACK: Rplayer(4, Stone.BLACK).weights,
        Stone.WHITE: Rplayer(4, Stone.WHITE).weights,
    }

    if black_wins != white_wins:
        winning_team = Stone.BLACK if black_wins > white_wins else Stone.WHITE
        with WEIGHTS_PATH.open('a', newline='') as weights_file:
            csv.writer(weights_file).writerow(team_weights[winning_team])

    for team, weights in team_weights.items():
        with weights_path_for(team).open('w', newline='') as weights_file:
            if team==1:
                csv.writer(weights_file).writerow(_mutate_weights(team_weights[winning_team]))
            else:
                csv.writer(weights_file).writerow(team_weights[winning_team])

def main(config):
    game = GameUI(config)
    b=0
    w=0
    games=config['games']
    for i in range(games):
        winner=game.play()
        if winner=="Black":
            b+=1
        else:
            w+=1
        if b*2>games or w*2>games:
            break
        game = GameUI(config)

    if config['player1']==4 and config['player2']==4:
        _save_training_results(b, w)

    print("Player 1 victories:"+str(b))
    print("Player 2 victories:"+str(w))

if __name__ == '__main__':
    size=-1
    player1=-1
    player2=-1
    while size<1:
        try:
            size=int(input("Enter board size: "))
        except ValueError:
            print("Must be an integer")
    while player1<0 or player1>7:
        try:
            player1=int(input("Who is playing BLACK?: [0] Random, [1] Human, [2] AI"))
        except ValueError:
            print("Must be an integer in the player list")
    while player2<0 or player2>7:
        try:
            player2=int(input("Who is playing WHITE?: [0] Random, [1] Human, [2] AI"))
        except ValueError:
            print("Must be an integer in the player list")
    config={
        'board_size': size,
        'black_stone': '○',
        'white_stone': '●',
        'enable_self_destruct': False,
        'player1': player1,
        'player2': player2,
        'games': 1 if player1==1 or player2==1 else 5
    }
    if player1==4 and player2==4:
        for i in range(10):
            main(config)
    else:
        main(config)
