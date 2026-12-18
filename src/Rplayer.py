from src.board import Board
from src.utils import Stone, make_2d_array, get_opposite_stone
from src.group import Group, GroupManager
from src.exceptions import (
    SelfDestructException, KoException, InvalidInputException)
import random
import math
import time
import csv
from pathlib import Path


BASELINE_WEIGHTS = (3, 3, 10, 2, 1, 40, 10, 2, 10)
WEIGHTS_PATH = Path(__file__).with_name("weights.csv")


def weights_path_for(team):
    if team == Stone.BLACK:
        team_name = "black"
    elif team == Stone.WHITE:
        team_name = "white"
    else:
        raise ValueError(f"Unsupported team: {team}")
    return WEIGHTS_PATH.with_name(
        f"{WEIGHTS_PATH.stem}_{team_name}{WEIGHTS_PATH.suffix}"
    )


class Rplayer:

    def __init__(self,complexity,team):
        self.complexity=complexity
        self.team=team
        self.depth=3 if complexity==3 or complexity ==4 else 1
        self.weights_path = weights_path_for(team)
        self.weights = self._load_weights() if complexity == 4 else BASELINE_WEIGHTS
        #print(self.team)
        #print(self.weights)

    def _load_weights(self):
        weights_path = self.weights_path if self.weights_path.exists() else WEIGHTS_PATH
        with weights_path.open(newline="") as weights_file:
            rows = [
                (line_number, row)
                for line_number, row in enumerate(csv.reader(weights_file), start=1)
                if row
            ]

        if not rows:
            raise ValueError(f"No weights found in {weights_path}")

        line_number, row = rows[-1]
        if len(row) != len(BASELINE_WEIGHTS):
            raise ValueError(
                f"{weights_path}:{line_number}: expected "
                f"{len(BASELINE_WEIGHTS)} weights, got {len(row)}"
            )

        try:
            weights = tuple(float(value) for value in row)
        except ValueError as exc:
            raise ValueError(
                f"{weights_path}:{line_number}: weights must be numeric"
            ) from exc

        if not all(math.isfinite(weight) for weight in weights):
            raise ValueError(f"{weights_path}:{line_number}: weights must be finite")
        return weights

    def _label_to_coord(self, label):
        if label.isnumeric():
            return int(label)
        if label.isalpha() and label >= 'A':
            diff = ord(label) - ord('A')
            if diff < 0:
                raise InvalidInputException
            return 10 + diff
        raise InvalidInputException
    
    def parse(self,move):
        y, x = move.strip().split()
        y = self._label_to_coord(y)
        x = self._label_to_coord(x)
        return y, x

    def get_move(self,game):
        timei=time.perf_counter()
        moves=game.get_legal_moves(self.team)
        if not moves:
            return 'pass'

        """if self.complexity>=10:
            best_moves=[]
            best=-math.inf
            games=10
            random.shuffle(moves)
            for i in range(min(len(moves),50)):
                move=moves[i]
                next=game.create_copy()
                y,x=self.parse(move)
                next._place_stone(self.team,y,x)
                score=self.play_out(next,games,True)
                if score>best:
                    best_moves.clear()
                    best=score
                if score==best:
                    best_moves.append(move)"""

        if True:
            best=-math.inf
            best_score=-math.inf
            best_moves=[]
            base=self.score(game)
            #print(base)
            random.shuffle(moves)
            alpha=-math.inf
            beta=math.inf
            check=min(len(moves),75)
            for val in range(check):
                move=moves[val]
                next=game.create_copy()
                y,x=self.parse(move)
                #print(str(y)+" "+str(x))
                next._place_stone(self.team,y,x)
                score=self.get_score(next,self.depth+1 if check<75 else 1,alpha,beta)
                if len(next.board)==9:
                    if x<6 and x>2 and y<6 and y>2:
                        score+=0.5
                elif len(next.board)==13:
                    if x<8 and x>4 and y<8 and y>4:
                        score+=1
                if score>=best:
                    if score> best:
                        best=score
                        best_moves.clear()
                    best_moves.append(move)
                best_score=max(best_score,self.score(next))
                alpha=max(alpha,best)
            if best_score<=base and len(moves)<2*len(game.board):
                best_moves.clear()
                best_moves.append('pass')
        
            #print(worst)
        timef=time.perf_counter()
        if game.printable:
            print(timef-timei)
        return random.choice(best_moves)

    def get_score(self,board,depth,alpha,beta):
        #print(str(depth)+" "+str(alpha)+" "+str(beta))
        maximizing = depth % 2 == 1
        team = self.team if maximizing else get_opposite_stone(self.team)
        best = -math.inf if maximizing else math.inf
        if depth<=1 or alpha>=beta:
            #if len(moves)>70:
            #    return self.early(board,False)
            return self.value(board,False)
        moves = board.get_legal_moves(team)
        random.shuffle(moves)
        if not moves:
            return self.value(board,False)
        for val in range(min(len(moves),10)):
            move=moves[val]
            next=board.create_copy()
            y,x=self.parse(move)
            next._place_stone(team,y,x)
            score=self.get_score(next,depth-1,alpha,beta)
            if maximizing:
                best=max(best,score)
                alpha=max(alpha,best)
            else:
                best=min(best,score)
                beta=min(beta,best)
            if alpha>=beta:
                #print("SKIPPED"+str(depth))
                break
           # print("DID NOT SKIP")
        return best

    def score(self,game):
        score=0
        scores=game.get_scores()
        score+=scores[self.team]*5
        score-=scores[get_opposite_stone(self.team)]*5
        return score
    
    def value(self,game,printed):
        score=0
        weights=self.weights
        scores=game.get_scores()
        score+=scores[self.team]*weights[0]
        score-=scores[get_opposite_stone(self.team)]*weights[1]
        if printed:
            print(score)
        if self.complexity>=3:
            mymoves=game.get_legal_moves(self.team)
            othermoves=game.get_legal_moves(get_opposite_stone(self.team))
            gm=game.gm
            checked=set()
            for x in range(len(game.board)):
                for y in range(len(game.board)):
                    if game.board[y][x]==Stone.BLACK or game.board[y][x]==Stone.WHITE:
                        #dist=max(abs(len(game.board/2-x)),abs(len(game.board/2-y)))
                        group=gm._get_group(y,x)
                        if group not in checked:
                            liberties=group.num_liberties
                            if game.board[y][x]==self.team:
                                safe=0
                                toTake=0
                                for liberty in group.liberties:
                                    if not liberty in othermoves:
                                        safe+=1
                                    else:
                                        toTake+=1
                                if safe>=2:
                                    score+=weights[2]
                                score+=len(group.coords)*liberties**weights[3]
                                score-=toTake*weights[4]
                                if liberties==1:
                                    score-=weights[5]
                            elif game.board[y][x]==get_opposite_stone(self.team):
                                safe=0
                                for liberty in group.liberties:
                                    if not liberty in mymoves:
                                        safe+=1
                                if safe>=2:
                                    score-=weights[6]
                                score-=len(group.coords)*liberties**weights[7]
                                if liberties==1:
                                    score+=weights[8]
                        checked.add(group)
            
        if printed:
            print(score)
        return score/10