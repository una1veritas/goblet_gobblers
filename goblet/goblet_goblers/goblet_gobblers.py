'''
Created on 2026/01/23

@author: sin
'''

class Board:
    
    def __init__(self):
        self.board = [0 for _ in range(9)]
        self.next_turn = 0 #blue
    
    def __str__(self):
        out = 'Board(\n'
        for r in range(0,5):
            if r % 2 == 1 :
                out += '-+-+-'
            else:
                out += ''.join([str(' sml SML'[self.top_goblet(r//2, c//2)[1]* 4 + self.top_goblet(r//2, c//2)[0]]) if c % 2 == 0 else '|' for c in range(0,5)])
            out += '\n'
        out += '\n)\n'
        return out
    
    def top_goblet(self, r, c):
        g = self.board[r*3 + c]
        sz = 0
        player = 0
        while True :
            if (g & 1) != 0 :
                player = 0
                sz += 1
            elif (g & 2) != 0 :
                player = 1
                sz += 1
            else:
                break
            g >>= 2
        return (sz, player)
    
    def place(self, r, c, size):
        if ( self.board[r*3+c] >> ((size - 1) * 2) ) > 0 :
            raise ValueError('incorrect placement.')
        if self.next_turn == 0 :
            self.board[r*3+c] |= 1 << ((size - 1) * 2)
            self.next_turn = 1
        else:
            self.board[r*3+c] |= 1 << ((size - 1) * 2 + 1)
            self.next_turn = 0
        
if __name__ == '__main__':
    ggboard = Board()
    print(ggboard)
    ggboard.place(0, 1, 1)
    print(ggboard)
    ggboard.place(0, 1, 2)
    print(ggboard)
    ggboard.place(1, 1, 1)
    print(ggboard)
    