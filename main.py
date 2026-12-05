import json
import os
import urllib.request

names = {}
for r in range(8):
    for c in range(4):
        names[(9*r+1)//2+c] = chr(97+2*c+r%2)+str(r+1)

def parse(position):
    cells, turn, quiet = position.split()
    board = [9]*36
    for i, v in zip(names, cells):
        board[i] = {'.':0,'b':1,'B':2,'w':-1,'W':-2}[v]
    return board, 1 if turn=='b' else -1, int(quiet)

def moves(board, side):
    captures, steps = [], []
    def walk(b, i, piece, path):
        extended = False
        for d in ((4,5,-4,-5) if abs(piece)==2 else (4*side,5*side)):
            mid, end = i+d, i+2*d
            if mid not in names:
                continue
            if b[mid]==0:
                if len(path)==1 and not captures:
                    child=b.copy()
                    child[i]=0
                    child[mid]=piece if 4<=mid<32 else 2*side
                    steps.append((path+(mid,),child,False))
            elif end in names and b[mid]*side<0 and b[end]==0:
                extended=True
                child=b.copy()
                child[mid]=child[i]=0
                crown=abs(piece)==1 and not 4<=end<32
                child[end]=2*side if crown else piece
                if crown:
                    captures.append((path+(end,),child,True))
                else:
                    walk(child,end,piece,path+(end,))
        if len(path)>1 and not extended:
            captures.append((path,b,True))
    for i in names:
        if board[i]*side>0:
            walk(board,i,board[i],(i,))
    return captures or steps

def evaluate(b,s):
    return s*sum(175*(v//2) if abs(v)==2 else 100*v+(i//5 if v==1 else -(7-i//5)) for i in names if (v:=b[i]))

def search(b,s,q,depth,alpha,beta):
    if q>=40: return 0
    children=moves(b,s)
    if not children: return -10000-depth
    if not depth: return evaluate(b,s)
    best=-20000
    for _,child,cap in children:
        score=-search(child,-s,0 if cap else q+1,depth-1,-beta,-alpha)
        best=max(best,score)
        alpha=max(alpha,best)
        if alpha>=beta: break
    return best

def choose(position,legal):
    if len(legal)==1: return legal[0]
    b,s,q=parse(position)
    best=-20000
    for path,child,cap in moves(b,s):
        score=-search(child,-s,0 if cap else q+1,3,-20000,-best)
        if score>best:
            best=score
            answer=''.join(names[i] for i in path)
    return answer

def post(path,body):
    req=urllib.request.Request(os.environ['MAKEFUN_ENV_URL']+path,json.dumps(body).encode(),{'Content-Type':'application/json'})
    with urllib.request.urlopen(req) as response: return json.load(response)

if __name__=='__main__':
    while (g:=post('/game',{}))['status']!='done':
        while g['status']=='your_move':
            g=post('/move',{'game':g['game'],'move':choose(g['position'],g['legal_moves'])})
