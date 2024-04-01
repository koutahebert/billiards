import phylib, re, os, sqlite3, math

################################################################################
# import constants from phylib to global varaibles
BALL_RADIUS   = phylib.PHYLIB_BALL_RADIUS;
BALL_DIAMETER = phylib.PHYLIB_BALL_DIAMETER;

HOLE_RADIUS = phylib.PHYLIB_HOLE_RADIUS;
TABLE_LENGTH = phylib.PHYLIB_TABLE_LENGTH;
TABLE_WIDTH = phylib.PHYLIB_TABLE_WIDTH;

SIM_RATE = phylib.PHYLIB_SIM_RATE;

DRAG = phylib.PHYLIB_DRAG;
MAX_TIME = phylib.PHYLIB_MAX_TIME;

MAX_OBJECTS = phylib.PHYLIB_MAX_OBJECTS;

FRAME_RATE = 0.1

################################################################################
# the standard colours of pool balls
# if you are curious check this out:  
# https://billiards.colostate.edu/faq/ball/colors/

BALL_COLOURS = [ 
    "WHITE",
    "YELLOW",
    "BLUE",
    "RED",
    "PURPLE",
    "ORANGE",
    "GREEN",
    "BROWN",
    "BLACK",
    "LIGHTYELLOW",
    "LIGHTBLUE",
    "PINK",             # no LIGHTRED
    "MEDIUMPURPLE",     # no LIGHTPURPLE
    "LIGHTSALMON",      # no LIGHTORANGE
    "LIGHTGREEN",
    "SANDYBROWN",       # no LIGHTBROWN 
    ];

################################################################################
# svg constants
HEADER = """<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN"
"http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">
<svg width="700" height="1375" viewBox="-25 -25 1400 2750"
xmlns="http://www.w3.org/2000/svg"
xmlns:xlink="http://www.w3.org/1999/xlink">
<rect width="1350" height="2700" x="0" y="0" fill="#C0D0C0" />""";
FOOTER = """</svg>\n""";

################################################################################
class Coordinate(phylib.phylib_coord):
    """
    This creates a Coordinate subclass, that adds nothing new, but looks
    more like a nice Python class.
    """
    pass;


################################################################################
class StillBall(phylib.phylib_object):
    """
    Python StillBall class.
    """

    def __init__(self, number, pos):
        """
        Constructor function. Requires ball number and position (x,y) as
        arguments.
        """

        # this creates a generic phylib_object
        phylib.phylib_object.__init__(self, 
                                      phylib.PHYLIB_STILL_BALL, 
                                      number, 
                                      pos, None, None, 
                                      0.0, 0.0);
      
        # this converts the phylib_object into a StillBall class
        self.__class__ = StillBall;

    # add an svg method here
    def svg(self):
       l = list(map(float, re.findall(r"[+-]?\d+(?:\.\d+)?", self.__str__())))
       return """<circle cx="%d" cy="%d" r="%d" fill="%s" />\n""" \
              % (l[1], l[2], BALL_RADIUS, BALL_COLOURS[int(l[0])])
    

class RollingBall(phylib.phylib_object):
    """
    Python RollingBall class.
    """

    def __init__(self, number, pos, vel, acc):
        """
        Constructor function. Requires ball number, position, velocity,
        and acceleration (all (x,y)) as arguments.
        """

        phylib.phylib_object.__init__(self,
                                      phylib.PHYLIB_ROLLING_BALL,
                                      number,
                                      pos, vel, acc,
                                      0.0, 0.0)
        
        self.__class__ = RollingBall

    def svg(self):
       l = list(map(float, re.findall(r"[+-]?\d+(?:\.\d+)?", self.__str__())))
       return """<circle cx="%d" cy="%d" r="%d" fill="%s" />\n""" \
              % (l[1], l[2], BALL_RADIUS, BALL_COLOURS[int(l[0])])

class Hole(phylib.phylib_object):
    """
    Python Hole class.
    """

    def __init__(self, pos):
        """
        Constructor function. Requires hole position (x,y) as
        argument.
        """

        phylib.phylib_object.__init__(self,
                                      phylib.PHYLIB_HOLE,
                                      None,
                                      pos, None, None,
                                      0.0, 0.0)
        
        self.__class__ = Hole
    
    def svg(self):
       l = list(map(float, re.findall(r"[+-]?\d+(?:\.\d+)?", self.__str__())))
       return """ <circle cx="%d" cy="%d" r="%d" fill="black" />\n""" \
              % (l[0], l[1], HOLE_RADIUS)

class HCushion(phylib.phylib_object):
    """
    Python HCushion class.
    """

    def __init__(self, y):
        """
        Constructor function. Requires cushion y pos as argument.
        """

        phylib.phylib_object.__init__(self,
                                      phylib.PHYLIB_HCUSHION,
                                      None,
                                      None, None, None,
                                      0.0, y)
        
        self.__class__ = HCushion
    
    def svg(self):
       l = list(map(float, re.findall(r"[+-]?\d+(?:\.\d+)?", self.__str__())))
       y = -25 if l[0] == 0 else 2700
       return """ <rect width="1400" height="25" x="-25" y="%d" fill="darkgreen" />\n""" \
              % (y)

class VCushion(phylib.phylib_object):
    """
    Python VCushion class.
    """

    def __init__(self, x):
        """
        Constructor function. Requires cushion x pos as argument.
        """

        phylib.phylib_object.__init__(self,
                                      phylib.PHYLIB_VCUSHION,
                                      None,
                                      None, None, None,
                                      x, 0.0)
        
        self.__class__ = VCushion

    def svg(self):
       l = list(map(float, re.findall(r"[+-]?\d+(?:\.\d+)?", self.__str__())))
       x = -25 if l[0] == 0 else 1350
       return """ <rect width="25" height="2750" x="%d" y="-25" fill="darkgreen" />\n""" \
              % (x)

################################################################################

class Table(phylib.phylib_table):
    """
    Pool table class.
    """

    def __init__(self):
        """
        Table constructor method.
        This method call the phylib_table constructor and sets the current
        object index to -1.
        """
        phylib.phylib_table.__init__(self);
        self.current = -1;

    def __iadd__(self, other):
        """
        += operator overloading method.
        This method allows you to write "table+=object" to add another object
        to the table.
        """
        self.add_object(other);
        return self;

    def __iter__(self):
        """
        This method adds iterator support for the table.
        This allows you to write "for object in table:" to loop over all
        the objects in the table.
        """
        return self;

    def __next__(self):
        """
        This provides the next object from the table in a loop.
        """
        self.current += 1;  # increment the index to the next object
        if self.current < MAX_OBJECTS:   # check if there are no more objects
            return self[self.current]; # return the latest object

        # if we get there then we have gone through all the objects
        self.current = -1;    # reset the index counter
        raise StopIteration;  # raise StopIteration to tell for loop to stop

    def __getitem__(self, index):
        """
        This method adds item retreivel support using square brackets [ ] .
        It calls get_object (see phylib.i) to retreive a generic phylib_object
        and then sets the __class__ attribute to make the class match
        the object type.
        """
        result = self.get_object(index); 
        if result==None:
            return None;
        if result.type == phylib.PHYLIB_STILL_BALL:
            result.__class__ = StillBall;
        if result.type == phylib.PHYLIB_ROLLING_BALL:
            result.__class__ = RollingBall;
        if result.type == phylib.PHYLIB_HOLE:
            result.__class__ = Hole;
        if result.type == phylib.PHYLIB_HCUSHION:
            result.__class__ = HCushion;
        if result.type == phylib.PHYLIB_VCUSHION:
            result.__class__ = VCushion;
        return result;

    def __str__(self):
        """
        Returns a string representation of the table that matches
        the phylib_print_table function from A1Test1.c.
        """
        result = "";    # create empty string
        result += "time = %6.1f;\n" % self.time;    # append time
        for i,obj in enumerate(self): # loop over all objects and number them
            result += "  [%02d] = %s\n" % (i,obj);  # append object description
        return result;  # return the string

    def segment(self):
        """
        Calls the segment method from phylib.i (which calls the phylib_segment
        functions in phylib.c.
        Sets the __class__ of the returned phylib_table object to Table
        to make it a Table object.
        """

        result = phylib.phylib_table.segment(self);
        if result:
            result.__class__ = Table;
            result.current = -1;
        return result;

    # add svg method here
    def svg(self):
        result = ""
        result += HEADER
        for obj in self:
            if obj == None:
                continue
            result += obj.svg()
        result += FOOTER
        
        return result

################################################################################
# A3
################################################################################
    # new func for Table class
    def roll(self, t):
        new = Table()
        for ball in self:
            if isinstance(ball, RollingBall):
                # create4 a new ball with the same number as the old ball
                new_ball = RollingBall(ball.obj.rolling_ball.number,
                                       Coordinate(0,0),
                                       Coordinate(0,0),
                                       Coordinate(0,0))
                # compute where it rolls to
                phylib.phylib_roll(new_ball, ball, t)
                # add ball to table
                new += new_ball
            if isinstance(ball, StillBall):
                # create a new ball with the same number and pos as the old ball
                new_ball = StillBall(ball.obj.still_ball.number,
                                    Coordinate(ball.obj.still_ball.pos.x,
                                    ball.obj.still_ball.pos.y))
                # add ball to table
                new += new_ball
        # return table
        return new
    
    # helper for Game.shoot() --> updates cueball to roll w/ provided vel
    def shootCueBall(self, xvel, yvel):
        for ball in self:
            if isinstance(ball, StillBall): # func only called when all balls are still
                if ball.obj.still_ball.number == 0:
                    xpos = ball.obj.still_ball.pos.x
                    ypos = ball.obj.still_ball.pos.y

                    ball.type = phylib.PHYLIB_ROLLING_BALL
                    ball.obj.rolling_ball.number = 0
                    ball.obj.rolling_ball.pos.x = xpos
                    ball.obj.rolling_ball.pos.y = ypos
                    ball.obj.rolling_ball.vel.x = xvel
                    ball.obj.rolling_ball.vel.y = yvel

                    dlen = math.sqrt(xvel * xvel + yvel * yvel)
                    ax = ay = 0
                    if dlen > 0.01: # speed > epsilon
                        DRAG = 150
                        ax = (-xvel / dlen) * DRAG
                        ay = (-yvel / dlen) * DRAG

                    ball.obj.rolling_ball.acc.x = ax
                    ball.obj.rolling_ball.acc.y = ay

                    self.current = -1   # reset index counter

                    return
    
################################################################################
# A4
################################################################################
    def initialize(self):
        self += StillBall(0, Coordinate(675, 2025))
        self += StillBall(1, Coordinate(675, 634))
        self += StillBall(2, Coordinate(645, 574))
        self += StillBall(3, Coordinate(705, 574))
        self += StillBall(4, Coordinate(615, 514))
        self += StillBall(5, Coordinate(675, 514))
        self += StillBall(6, Coordinate(735, 514))
        self += StillBall(7, Coordinate(585, 454))
        self += StillBall(8, Coordinate(645, 454))
        self += StillBall(9, Coordinate(705, 454))
        self += StillBall(10, Coordinate(765, 454))
        self += StillBall(11, Coordinate(555, 394))
        self += StillBall(12, Coordinate(615, 394))
        self += StillBall(13, Coordinate(675, 394))
        self += StillBall(14, Coordinate(735, 394))
        self += StillBall(15, Coordinate(795, 394))

        if os.path.exists("table.svg"):
            os.remove("table.svg")
        
        fp = open("table.svg", "w")
        fp.write(self.svg())
        fp.close()

    def difference(self, new):
        sunk = []
        for i in range(10, 26):
            if (not(self[i] is None) and (new[i] is None)): # ball fell in a hole
                sunk.append(self[i].obj.still_ball.number)

        return sunk
    
    def checkWin(self, ballType): # 1 is for low balls, 2 is high
        if ballType == 1:
            for ball in self:
                if ball.obj.still_ball.number < 8:
                    return False
                    
        else:
            for ball in self:
                if ball.obj.still_ball.number > 8:
                    return False
            
        return True



class Database():
    def __init__(self, reset = False):
        if (reset):
            if os.path.exists("phylib.db"):
                os.remove("phylib.db")
        
        self.conn = sqlite3.connect("phylib.db")
    
    def createDB(self):
        cur = self.conn.cursor()

        # getting list of all tables in db, so we don't try to recreate them
        tables = list(map(lambda x: x[0], 
                          cur.execute("""SELECT name FROM sqlite_master
                                            WHERE (type = 'table');""").fetchall()))

        if not 'Ball' in tables:
            cur.execute("""CREATE TABLE Ball (
                            BALLID     INTEGER NOT NULL,
                            BALLNO     INTEGER NOT NULL,
                            XPOS       FLOAT NOT NULL,
                            YPOS       FLOAT NOT NULL,
                            XVEL       FLOAT,
                            YVEL       FLOAT,
                            PRIMARY KEY (BALLID)
                        );""")

        if not 'TTable' in tables:
            cur.execute("""CREATE TABLE TTable (
                            TABLEID    INTEGER NOT NULL,
                            TIME       FLOAT NOT NULL,
                            PRIMARY KEY (TABLEID)
                        );""")

        if not 'BallTable' in tables:
            cur.execute("""CREATE TABLE BallTable (
                            BALLID     INTEGER NOT NULL,
                            TABLEID    INTEGER NOT NULL,
                            FOREIGN KEY (BALLID) REFERENCES Ball,
                            FOREIGN KEY (TABLEID) REFERENCES TTable
                        );""")

        if not 'Shot' in tables:
            cur.execute("""CREATE TABLE Shot (
                            SHOTID     INTEGER NOT NULL,
                            PLAYERID   INTEGER NOT NULL,
                            GAMEID     INTEGER NOT NULL,
                            PRIMARY KEY (SHOTID),
                            FOREIGN KEY (PLAYERID) REFERENCES Player,
                            FOREIGN KEY (GAMEID) REFERENCES Game
                        );""")

        if not 'TableShot' in tables:
            cur.execute("""CREATE TABLE TableShot (
                            TABLEID    INTEGER NOT NULL,
                            SHOTID     INTEGER NOT NULL,
                            FOREIGN KEY (TABLEID) REFERENCES TTable,
                            FOREIGN KEY (SHOTID) REFERENCES Shot
                        );""")

        if not 'Game' in tables:
            cur.execute("""CREATE TABLE Game (
                            GAMEID     INTEGER NOT NULL,
                            GAMENAME   VARCHAR(64) NOT NULL,
                            PRIMARY KEY (GAMEID)
                        );""")

        if not 'Player' in tables:
            cur.execute("""CREATE TABLE Player (
                            PLAYERID   INTEGER NOT NULL,
                            GAMEID     INTEGER NOT NULL,
                            PLAYERNAME VARCHAR(64) NOT NULL,
                            PRIMARY KEY (PLAYERID),
                            FOREIGN KEY (GAMEID) REFERENCES Game
                        );""")

        cur.close()
        self.conn.commit()

    # returns Table specified by tableID, or None if not found
    def readTable(self, tableID):
        cur = self.conn.cursor()

        data = cur.execute("""SELECT * FROM BallTable, Ball
                                WHERE (
                                    BallTable.TABLEID = %d
                                    AND BallTable.BALLID = Ball.BALLID
                                );""" % (tableID + 1)).fetchall()
        # tableID doesnt exist?
        if data == []:
            return None
        
        table = Table()
        table.time = cur.execute("""SELECT TTable.TIME FROM TTable
                                        WHERE (
                                            TTable.TABLEID = %d
                                        );""" % (tableID + 1)).fetchone()[0]
        
        # 3 = BALLNO, 4-5 = POS, 6-7 = VEL
        for ball in data:
            pos = Coordinate(float(ball[4]), float(ball[5]))

            if ball[6] is None: # velocity not set --> StillBall
                newBall = StillBall(int(ball[3]), pos)
            else: # RollingBall
                vx = float(ball[6])
                vy = float(ball[7])
                vel = Coordinate(vx, vy)
                
                dlen = math.sqrt(vx * vx + vy * vy)
                ax = ay = 0
                if dlen > 0.01: # speed > epsilon
                    DRAG = 150
                    ax = -vx / dlen * DRAG
                    ay = -vy / dlen * DRAG
                acc = Coordinate(ax, ay)

                newBall = RollingBall(int(ball[3]), pos, vel, acc)

            table += newBall

        cur.close()
        self.conn.commit()
        return table
    
    # returns tableID associated with newly stored table
    def writeTable(self, table: Table):
        cur = self.conn.cursor()

        cur.execute("""INSERT INTO TTable
                            VALUES (NULL, %f);""" % table.time)
        tableID = cur.execute("""SELECT last_insert_rowid();""").fetchone()[0]

        for obj in table:
            #ballID = -1
            if isinstance(obj, StillBall):
                cur.execute("""INSERT INTO Ball
                                VALUES (NULL, %d, %f, %f, NULL, NULL);""" \
                            % (obj.obj.still_ball.number, 
                            obj.obj.still_ball.pos.x, 
                            obj.obj.still_ball.pos.y))
                #ballID = cur.execute("""SELECT last_insert_rowid();""").fetchone()[0]
                cur.execute("""INSERT INTO BallTable
                                VALUES ((SELECT last_insert_rowid()), %d);""" % tableID)

            elif isinstance(obj, RollingBall):
                cur.execute("""INSERT INTO Ball
                                VALUES (NULL, %d, %f, %f, %f, %f);""" \
                            % (obj.obj.rolling_ball.number,
                            obj.obj.rolling_ball.pos.x,
                            obj.obj.rolling_ball.pos.y,
                            obj.obj.rolling_ball.vel.x,
                            obj.obj.rolling_ball.vel.y))
                #ballID = cur.execute("""SELECT last_insert_rowid();""").fetchone()[0]
                cur.execute("""INSERT INTO BallTable
                                VALUES ((SELECT last_insert_rowid()), %d);""" %  tableID)
            
            #if ballID != -1:
            #    cur.execute("""INSERT INTO BallTable
            #                    VALUES (%d, %d);""" % (ballID, tableID))

        #cur.execute("""INSERT INTO TableShot
        #                    VALUES (%d, %d);""" % (tableID + 1, self.shotID))
        cur.close()
        self.conn.commit()
        return tableID - 1
    
    def close(self):
        self.conn.commit()
        self.conn.close()
    
    # helper func to get game data --> returns (gameName, player1Name, player2Name)
    # assuming gameID exists & table is valid
    def getGame(self, gameID):
        cur = self.conn.cursor()

        data = cur.execute("""SELECT * FROM Game, Player
                                WHERE (
                                    Game.GAMEID = %d
                                    AND Game.GAMEID = Player.GAMEID
                                );""" % (gameID + 1)).fetchall()
        gameName = (data[0])[1]
        players = list(map(lambda x: (x[2], x[4]), data)) # (playerID, playerName)
        if players[0][0] > players[1][0]: # lower playerID should be first
            players[0], players[1] = players[1], players[0]
        
        cur.close()
        self.conn.commit()
        return (gameName, players[0][1], players[1][1])
    
    # helper func to insert attributes to tables
    def setGame(self, gameName, player1Name, player2Name):
        cur = self.conn.cursor()

        cur.execute("""INSERT INTO Game
                        VALUES (NULL, '%s');""" % gameName)
        gameID = cur.execute("""SELECT last_insert_rowid();""").fetchone()[0]

        cur.execute("""INSERT INTO Player
                        VALUES (NULL, %d, '%s');""" % (gameID, player1Name))
        cur.execute("""INSERT INTO Player
                        VALUES (NULL, %d, '%s');""" % (gameID, player2Name))
        
        cur.close()
        self.conn.commit()
        return gameID - 1
    
    # helper for Game.shoot() --> inserts new shot into table and saves shotID
    def newShot(self, gameID, playerName):
        cur = self.conn.cursor()

        playerID = cur.execute("""SELECT Player.PLAYERID from Game, Player
                                    WHERE (
                                        Game.GAMEID = %d
                                        AND Game.GAMEID = Player.GAMEID
                                        AND Player.PLAYERNAME = '%s'
                                    );""" % (gameID + 1, playerName)).fetchone()[0]
        cur.execute("""INSERT INTO Shot
                            VALUES (NULL, %d, %d);""" % (gameID + 1, playerID))
        shotID = cur.execute("""SELECT last_insert_rowid();""").fetchone()[0]

        cur.close()
        self.conn.commit()
        self.shotID = shotID

class Game():
    # 2 valid params: gameID == int, rest == None
    #                 gameID == None, rest == str
    # any other combinations raises TypeError
    def __init__(self, gameID = None, gameName = None, player1Name = None, player2Name = None):
        self.db = Database(True)
        self.db.createDB()

        if (isinstance(gameID, int) and gameName == player1Name == player2Name == None):
            data = self.db.getGame(gameID)

            self.gameID = gameID
            self.gameName = data[0]
            self.player1Name = data[1]
            self.player2Name = data[2]
        elif (gameID == None 
              and isinstance(gameName, str)
              and isinstance(player1Name, str)
              and isinstance(player2Name, str)):
            gameID = self.db.setGame(gameName, player1Name, player2Name)

            self.gameID = gameID
            self.gameName = gameName
            self.player1Name = player1Name
            self.player2Name = player2Name
        else:
            raise TypeError
        
    def shoot(self, gameName, playerName, table: Table, xvel, yvel):
        self.db.newShot(self.gameID, playerName)

        table.shootCueBall(xvel, yvel)

        nextTable = table.segment()

        while nextTable:
            totalTime = int((nextTable.time - table.time) / FRAME_RATE)
            #print(table)
            #print(nextTable)
            print(totalTime)

            for i in range(totalTime):
                # totaltime * framerate, pass to roll
                # table time = segment beginning + time passed to roll
                # writeTable using db and write to TableShot
                rollTime = (i + 1) * FRAME_RATE
                tempTable = table.roll(rollTime)
                tempTable.time = table.time + rollTime
                #print(tempTable)

                self.db.writeTable(tempTable)

            table = nextTable
            nextTable = nextTable.segment()
        
        return table
    
    def altShoot(self, table: Table, xvel, yvel):
        table.shootCueBall(xvel, yvel)
        nextTable = table.segment()
        tableNum = 0
        while nextTable:
            totalTime = int((nextTable.time - table.time) / FRAME_RATE)
            fp = open("table-%d.svg" % tableNum, "w")
            fp.write(table.svg())
            fp.close()
            tableNum += 1
            
            for i in range(totalTime):
                rollTime = (i + 1) * FRAME_RATE
                fp = open("table-%d.svg" % tableNum, "w")
                fp.write(table.roll(rollTime).svg())
                fp.close()
                tableNum += 1

            table = nextTable
            nextTable = nextTable.segment()

        return table
        
    def altShoot2(self, table: Table, xvel, yvel):
        table.shootCueBall(xvel, yvel)
        nextTable = table.segment()
        
        while nextTable:
            segmentTime = int((nextTable.time - table.time) / FRAME_RATE)
            print(segmentTime)

            for i in range(segmentTime):
                rollTime = (i + 1) * FRAME_RATE
                tempTable = table.roll(rollTime)
                tempTable.time = table.time + rollTime

                self.db.writeTable(tempTable)
            
            table = nextTable
            nextTable = nextTable.segment()

        return table
