import sys, cgi, re, os, math, Physics, random

from http.server import HTTPServer, BaseHTTPRequestHandler;
from urllib.parse import urlparse, parse_qsl;

p1 = None
p2 = None
low = -1
turn = -1
table = None
game = None

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path in ["/index.html"]:
            data = dict(parse_qsl(parsed.query))

            fp = open("." + self.path, "r")
            content = fp.read() % data

            self.send_response(200) # OK
            self.send_header("Content-type", "text/html")
            self.send_header("Content-length", len(content))
            self.end_headers()

            self.wfile.write(bytes(content, "utf-8"))
            fp.close()

        elif parsed.path in ["/shoot.html"]:
            global p1, p2, low, turn, table, game
            if (p1 is None and p2 is None):     # init global vars & table
                names = parse_qsl(parsed.query)
                p1 = names[0][1]
                p2 = names[1][1]
                table = Physics.Table()
                turn = random.randint(1, 2)
                table.initialize()
                game = Physics.Game(None, "game1", p1, p2)

            fp = open("table.svg", "r")

            code = '<html>\n' \
                    + '<head>\n' \
                    + '<script src="https://ajax.googleapis.com/ajax/libs/jquery/3.6.3/jquery.min.js"></script>\n' \
                    + '<script src="test.js"></script>\n' \
                    + '</head>\n' \
                    + '<body>\n' \
                    + '<div id="svg_box">\n'
            
            lines = fp.readlines()
            for line in lines:
                code += line
            
            fp.close()

            code += '</div></br></br>\n'
            
            if low == -1: # high/low not decided
                if turn == 1: # p1's turn
                    code += '<div id="p1">' + p1 + '   <--- CURRENT TURN</div>\n' \
                            + '<div id="p2">' + p2 + '</div>\n'
                else:
                    code += '<div id="p1">' + p1 + '</div>\n' \
                            + '<div id="p2">' + p2 + '   <--- CURRENT TURN</div>\n'
            elif low == 1: # p1 is low
                if turn == 1: # p1's turn
                    code += '<div id="p1">' + p1 + ': low   <--- CURRENT TURN</div>\n' \
                            + '<div id="p2">' + p2 + ': high</div>\n'
                else:
                    code += '<div id="p1">' + p1 + ': low</div>\n' \
                            + '<div id="p2">' + p2 + ': high   <--- CURRENT TURN</div>\n'
            else:
                if turn == 1: # p1's turn
                    code += '<div id="p1">' + p1 + ': high   <--- CURRENT TURN</div>\n' \
                            + '<div id="p2">' + p2 + ': low</div>\n'
                else:
                    code += '<div id="p1">' + p1 + ': high</div>\n' \
                            + '<div id="p2">' + p2 + ': low   <--- CURRENT TURN</div>\n'

                
            code += '<a href = "animation.html" target="_blank">See animation:</a>\n' \
                    + '</body>\n</html>'

            self.send_response(200) # OK
            self.send_header("Content-type", "text/html")
            self.send_header("Content-length", len(code))
            self.end_headers()

            # send to browser
            self.wfile.write(bytes(code, "utf-8"))

        elif re.search("/table-\d+.svg", parsed.path):
            try:
                fp = open("." + self.path, "r")
                content = fp.read()

                self.send_response(200) # OK
                self.send_header("Content-type", "image/svg+xml")
                self.send_header("Content-length", len(content))
                self.end_headers()

                self.wfile.write(bytes(content, "utf-8"))
                fp.close()
            except:
                # svg file doesn't exist
                self.send_response(404) # not OK
                self.end_headers()
                self.wfile.write(bytes("404: %s not found." % self.path, "utf-8"))

        elif parsed.path in ["/test.js", "/animate.js"]:
            fp = open("." + self.path, "r")
            content = fp.read()

            self.send_response(200)
            self.end_headers()
            self.wfile.write(bytes(content, "utf-8"))
            fp.close()

        elif parsed.path in ["/animation.html"]:
            fp = open("." + self.path, "r")
            content = fp.read()

            self.send_response(200) # OK
            self.send_header("Content-type", "text/html")
            self.send_header("Content-length", len(content))
            self.end_headers()

            self.wfile.write(bytes(content, "utf-8"))
            fp.close()

        elif parsed.path in ["/svg"]:
            time = round(float(parse_qsl(parsed.query)[0][1]), 1)
            cur = game.db.conn.cursor()

            tableID = cur.execute("""SELECT TableID FROM TTable
                                        WHERE (TTable.TIME = %f)
                                        ORDER BY TableID DESC LIMIT 1;""" \
                                    % time).fetchone()[0]
            
            content = game.db.readTable(tableID).svg()

            self.send_response(200) # OK
            self.send_header("Content-type", "image/svg+xml")
            self.send_header("Content-length", len(content))
            self.end_headers()

            self.wfile.write(bytes(content, "utf-8"))

        else:
            self.send_response(404) # not OK
            self.end_headers()
            self.wfile.write(bytes("404: %s not found." % self.path, "utf-8"))

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path in ["/takeshot"]:
            global p1, p2, low, turn, table, game

            form = cgi.FieldStorage(fp = self.rfile,
                                    headers = self.headers,
                                    environ = {'REQUEST_METHOD': 'POST',
                                               'CONTENT_TYPE': self.headers['Content-Type']})

            oldTable = table
            newTable = game.altShoot2(table, float(form["dx"].value), float(form["dy"].value))

            sunk = oldTable.difference(newTable)

            # check if:
            # 8-ball sunk: 
            #   low = -1 --> other player wins
            #   current player is high & all highs are gone --> current wins
            #   current player is low & all lows are gone --> current wins

            # high sunk:
            #   low = -1 --> low = other player
            #   current player is high --> turn stays the same
            #   current player is low --> turn switches

            keepTurn = False
            for num in sunk:
                if num == 8: # 8-ball
                    if low == -1: # other player auto wins
                        win(3 - turn)
                    elif low == turn: # did you sink your balls first?
                        if (newTable.checkWin(1)):
                            win(turn)
                        else:
                            win(3 - turn)
                    elif low != turn:
                        if (newTable.checkWin(2)):
                            win(turn)
                        else:
                            win(3 - turn)
                    else:
                        win(3 - turn)
                
                elif num == 0: # sunk cue
                    newTable += Physics.StillBall(0, Physics.Coordinate(675, 2025))
                
                elif num < 8: # sunk low
                    if low == -1: # current player is now low
                        low = turn
                    elif low == turn: # go again
                        keepTurn = True                
                
                else: # sunk high
                    if low == -1: # other player is now low
                        low = 3 - turn
                    elif low != turn: # go again
                        keepTurn = True

            table = newTable
            table.time = 0.0
            if not keepTurn:
                turn = 3 - turn
            
            # generate svg for new table
            os.remove("table.svg")
            fp = open("table.svg", "w")
            fp.write(table.svg())
            fp.close()
            
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            

def win(playerNum):
    if playerNum == 1:
        print(p1 + " wins!")
    else:
        print(p2 + " wins!")
    

httpd = HTTPServer(('localhost', int(sys.argv[1])), Handler)
print("Server listing in port:  ", int(sys.argv[1]))
httpd.serve_forever()
