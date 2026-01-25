'''
Created on 2026/01/23

@author: sin
'''
import sys
from collections import deque
#from itertools import product
from sqlite3intset import SQLite3IntSet

class bitarray:
    BITWIDTH = 6
    BITMASK = (1 << BITWIDTH) - 1
    
    def __init__(self, width, value = None):
        bitarray.BITWIDTH = width
        bitarray.BITMASK = (1 << bitarray.BITWIDTH) - 1
        if value == None :
            self.bits = 0
        elif isinstance(value, bitarray) :
            self.bits = value.bits
        elif isinstance(value, int) :
            self.bits = value
        else:
            raise ValueError(f'Unexpected initializer {value} ({type(value)})')
        
    
    def __len__(self):
        val = self.bits
        counter = 0
        while val > 0 :
            val >>= self.BITWIDTH
            counter += 1
        return counter
    
    def __getitem__(self, index):
        # supports single index or slice automatically because self._data does
        return self.BITMASK & (self.bits >> (self.BITWIDTH * index))
    
    def set(self, ix, val):
        val &= self.BITMASK
        self.bits &= ~(self.BITMASK << (self.BITWIDTH * ix))
        self.bits |= (val << (self.BITWIDTH * ix))
        
    def __setitem__(self, index, value):
        # validate values before storing
        if isinstance(index, slice):
            # allow assigning an iterable of ints for slices
            if not all(isinstance(x, int) for x in value):
                raise ValueError("slice assignment requires integers")
            self.set(index, value)
        else:
            if not isinstance(value, int):
                raise ValueError("only integers allowed")
            self.set(index, value)
    
    def __repr__(self):
        return 'bitarray(' + str(self)
    
    def __bin__(self):
        return bin(self.bits)
    
    def __str__(self):
        return str(tuple([self[i] for i in range(len(self))]))
    
    def intvalue(self):
        return self.bits

    def hex(self):
        return hex(self.bits)
    
    def bin(self):
        return bin(self.bits)
    
class GobletGobblersBoard:
    
    def __init__(self, board = None):
        if board == None :
            self.board = bitarray(6)
            self.next_turn = 0 #blue
            self.blue = [2, 2, 2]
            self.orange = [2, 2, 2]
            self.moves_count = 0
        elif isinstance(board, GobletGobblersBoard) :
            self.board = bitarray(6, board.board)
            self.next_turn = board.next_turn
            self.blue = [e for e in board.blue]
            self.orange = [e for e in board.orange]
            self.moves_count = board.moves_count
        else:
            raise ValueError(f'{board} is not allowed as initializer ({type(board)})')
        return
    
    def __str__(self):
        out = ''
        for r in range(3):
            out += ''.join([self.cell_view(r, c) for c in range(3)])
            out += '\n'
        return out
    
    def __repr__(self):
        out = 'GobletGobblersBoard(\'n'
        out += self.__str__()
        out += '\')\n'
        return out
    
    def moves(self):
        return self.moves_count
    
    def player_in_turn(self):
        if self.next_turn == 0 :
            return 'blue'
        else:
            return 'orange'
    
    def cell_view(self, r, c):
        bp = self.cell_top(r * 3 + c)
        return '_,˚xoXO'[bp]
    
    def cell_top(self, ix):
        p = self.board[ix]
        bit = 1<<5
        for pos in range(6,0,-1):
            if (p & bit) != 0 :
                return pos
            bit >>= 1
        return 0
        
    def place(self, r, c, size):
        if size > 0 and size < 6 and ( self.board[r*3+c] >> ((size - 1) * 2) ) > 0 :
            return False #raise ValueError('incorrect placement.')
        if self.next_turn == 0 and self.blue[size - 1] > 0 :
            self.board[r*3+c] |= 1 << ((size - 1) * 2)
            self.next_turn = 1
            self.blue[size - 1] -= 1
            self.moves_count += 1
            return True
        elif self.next_turn == 1 and self.orange[size - 1] > 0 :
            self.board[r*3+c] |= 1 << ((size - 1) * 2 + 1)
            self.next_turn = 0
            self.orange[size - 1] -= 1
            self.moves_count += 1
            return True
        return False
    
    def winner(self):
        for s in ((0, 1, 2), (3, 4, 5),(6, 7, 8),(0, 3, 6),(1, 4, 7),(2, 5, 8),(0, 4, 8),(2, 4, 6)) :
            if all([self.cell_top(ix) % 2 == 1 for ix in s]) :
                #print([self.cell_top(ix) % 2 for ix in s])
                return 1
            elif all([ self.cell_top(ix) > 0 and (self.cell_top(ix) % 2 == 0) for ix in s]) :
                return 2
        return 0
    
    
def search(ggboard, intset):
    intset.clear()
    path = deque()
    path.append( [ggboard, 0] ) # board, search start move
    settled = 0
    while len(path) > 0 :
        board, startmove = path[-1]
        for ix in range(startmove, 3*3*(4-1)) : 
            r, c, sz = ix//3//3, (ix//3)%3, (ix%3)+1
            #print(r,c,sz)
            newboard = GobletGobblersBoard(board)
            if not newboard.place(r, c, sz) :
                continue
            if newboard.winner() > 0 :
                if newboard.board.intvalue() in intset :
                    continue
                print(f'{newboard.board.hex()},{newboard.winner()},{newboard.moves()}') #\n{newboard}')
                intset.add(newboard.board.intvalue())
                #print(f'winner {newboard.winner()} moves {newboard.moves()}\n{newboard}')
                #if newboard.moves() > moves :
                settled += 1
                if settled % 10000 == 0 :
                    sys.stderr.write(f'winner {newboard.winner()} moves {newboard.moves()}\n{newboard}')
                continue
            else:
                path[-1][1] = ix + 1
                path.append( [newboard, 0] )
                break
        else:
            path.pop()
    return
    
if __name__ == '__main__':
    ggboard = GobletGobblersBoard()
    with SQLite3IntSet("/Volumes/Media_SSD/intset.db") as intset:
        search(ggboard,intset)