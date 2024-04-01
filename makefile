CC = clang
CFLAGS = -Wall -std=c99 -pedantic

phylib.o: phylib.c phylib.h
	$(CC) $(CFLAGS) -c phylib.c -fPIC -o phylib.o

libphylib.so: phylib.o
	$(CC) phylib.o -shared -lm -o libphylib.so

phylib_wrap.c phylib.py:
	swig -python phylib.i

phylib_wrap.o: phylib_wrap.c
	$(CC) $(CFLAGS) -c phylib_wrap.c -fPIC -I/usr/include/python3.11 -o phylib_wrap.o

_phylib.so: phylib_wrap.o libphylib.so
	$(CC) $(CFLAGS) phylib_wrap.o -shared -lpython3.11 -lphylib -L. -L/usr/lib/python3.11 -o _phylib.so

clean:
	rm -f *.o *.so *.svg phylib_wrap.c
