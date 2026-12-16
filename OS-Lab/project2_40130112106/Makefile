CC      = gcc
CFLAGS  = -Wall -g -pthread
TARGET  = chat

all: $(TARGET)

$(TARGET): chat.c
	$(CC) $(CFLAGS) -o $(TARGET) chat.c

clean:
	rm -f $(TARGET) *.o fifo1 fifo2

.PHONY: all clean
