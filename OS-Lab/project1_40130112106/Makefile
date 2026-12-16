CC      = gcc
CFLAGS  = -Wall -g
TARGET  = cmd_executor

all: $(TARGET)

$(TARGET): cmd_executor.c
	$(CC) $(CFLAGS) -o $(TARGET) cmd_executor.c

clean:
	rm -f $(TARGET) *.o

.PHONY: all clean
