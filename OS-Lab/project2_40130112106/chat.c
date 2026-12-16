/*
 * chat.c - two-way chat over named pipes (FIFO)
 *
 * Usage: ./chat <your_username>
 *
 * Two FIFOs with fixed names are used:
 *   fifo1 : user A -> reads,  user B -> writes
 *   fifo2 : user A -> writes, user B -> reads
 * "A" is whoever starts first, i.e. whoever manages to create fifo1 itself
 * (mkfifo is atomic: exactly one process gets success, the other EEXIST,
 * so there is no race condition).
 *
 * Two threads run at the same time:
 *   sender   - reads the keyboard and writes "[name] text" to the FIFO
 *   receiver - reads the FIFO and prints what arrives
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <pthread.h>
#include <unistd.h>
#include <sys/stat.h>
#include <sys/types.h>

#define FIFO1     "fifo1"
#define FIFO2     "fifo2"
#define MAX_NAME  32
#define MAX_MSG   512

static const char *username;
static int read_fd  = -1;            /* FIFO we receive from */
static int write_fd = -1;            /* FIFO we send to      */
static volatile int running = 1;     /* cleared by quit      */

/* Create a FIFO; "already exists" is fine. Returns 1 if we created it. */
static int make_fifo(const char *path)
{
    if (mkfifo(path, 0666) == 0)
        return 1;
    if (errno != EEXIST) {
        perror(path);
        exit(EXIT_FAILURE);
    }
    return 0;
}

/* Thread 1: keyboard -> FIFO */
static void *sender(void *arg)
{
    char text[MAX_MSG];
    char msg[MAX_NAME + MAX_MSG + 8];
    (void)arg;

    while (running && fgets(text, sizeof(text), stdin) != NULL) {
        text[strcspn(text, "\r\n")] = '\0';

        if (strcmp(text, "quit") == 0)
            break;
        if (text[0] == '\0')
            continue;

        int len = snprintf(msg, sizeof(msg), "[%s] %s\n", username, text);
        if (write(write_fd, msg, len) == -1)
            perror("write");        /* e.g. peer side is gone; keep running */
    }

    running = 0;                    /* tell the receiver to stop too */
    return NULL;
}

/* Thread 2: FIFO -> screen */
static void *receiver(void *arg)
{
    char buf[MAX_NAME + MAX_MSG + 8];
    struct pollfd pfd = { .fd = read_fd, .events = POLLIN };
    (void)arg;

    while (running) {
        int r = poll(&pfd, 1, 200);          /* wake up regularly to see `running` */
        if (r < 0) {
            if (errno == EINTR)
                continue;
            perror("poll");
            break;
        }
        if (r == 0)
            continue;

        ssize_t n = read(read_fd, buf, sizeof(buf));
        if (n > 0) {
            if (write(STDOUT_FILENO, buf, n) == -1)
                perror("write");
        } else if (n < 0 && errno != EINTR) {
            perror("read");
            break;
        }
    }
    return NULL;
}

int main(int argc, char *argv[])
{
    if (argc != 2 || argv[1][0] == '\0' || strlen(argv[1]) >= MAX_NAME) {
        fprintf(stderr, "Usage: %s <your_username>\n", argv[0]);
        return EXIT_FAILURE;
    }
    username = argv[1];

    /* create both FIFOs if missing; creating fifo1 decides our role */
    int first = make_fifo(FIFO1);
    make_fifo(FIFO2);

    const char *in_path  = first ? FIFO1 : FIFO2;
    const char *out_path = first ? FIFO2 : FIFO1;

    /*
     * O_RDWR never blocks in open(), so the two programs can be started in
     * any order without waiting for each other (and we never get EOF when the
     * other side closes its end).
     */
    read_fd = open(in_path, O_RDWR);
    if (read_fd == -1) {
        perror(in_path);
        return EXIT_FAILURE;
    }
    write_fd = open(out_path, O_RDWR);
    if (write_fd == -1) {
        perror(out_path);
        close(read_fd);
        return EXIT_FAILURE;
    }

    printf("[%s] (Enter your message)\n", username);
    fflush(stdout);

    pthread_t t_send, t_recv;
    if (pthread_create(&t_send, NULL, sender, NULL) != 0 ||
        pthread_create(&t_recv, NULL, receiver, NULL) != 0) {
        fprintf(stderr, "pthread_create failed\n");
        running = 0;
        return EXIT_FAILURE;
    }

    pthread_join(t_send, NULL);
    pthread_join(t_recv, NULL);

    close(read_fd);
    close(write_fd);
    unlink(FIFO1);
    unlink(FIFO2);
    return EXIT_SUCCESS;
}
