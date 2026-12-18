"""
    def play_out(self,game,games,other):
        #print(games)
        if game.is_over():
            return self._playout_result(game)

        team=self.team if not other else get_opposite_stone(self.team)
        if games>0:
            next_games=math.floor((games-1)/2)
            score=0
            for _ in range(2):
                next_game=game.create_copy()
                moves=next_game.get_legal_moves(team)
                if moves:
                    y,x=self.parse(random.choice(moves))
                    next_game._place_stone(team,y,x)
                else:
                    next_game.pass_turn()
                score+=self.play_out(next_game,next_games,not other)
            return score/2

        rollout=game.create_copy()
        board_area=rollout.board_size**2
        for ply in range(board_area*2):
            if rollout.is_over():
                break
            moves=rollout.get_legal_moves(team)
            if moves:
                y,x=self.parse(random.choice(moves))
                rollout._place_stone(team,y,x)
            else:
                rollout.pass_turn()
            team=get_opposite_stone(team)

        return self._playout_result(rollout)

    def _playout_result(self,game):
        scores=game.get_scores()
        black=scores[Stone.BLACK]
        white=scores[Stone.WHITE]+6
        if self.team==Stone.WHITE:
            return 1 if white>=black else 0
        return 1 if black>white else 0

        def early(self,game,printed):
            score=0
            scores=game.get_scores()
            score+=scores[self.team]*3
            score-=scores[get_opposite_stone(self.team)]*3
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
                                    for liberty in group.liberties:
                                        if not liberty in othermoves:
                                            safe+=1
                                        else:
                                            toTake+=1
                                    if safe>=2:
                                        score+=20
                                    score+=len(group.coords)*liberties**2
                                    score+=5
                                    if liberties==1:
                                        score-=40
                                elif game.board[y][x]==get_opposite_stone(self.team):
                                    safe=0
                                    for liberty in group.liberties:
                                        if not liberty in mymoves:
                                            safe+=1
                                    if safe>=2:
                                        score-=10
                                    score-=len(group.coords)*liberties**2
                                    if liberties==1:
                                        score+=10
                            checked.add(group)
            return score/10
"""