#include <stdio.h>
#include <stdlib.h>
#include <fcntl.h>
#include <unistd.h>
#include <sys/types.h>
#include <sys/wait.h>

int main(void) {
    int fd[2];

    if (pipe(fd) == -1) {
        perror("pipe");
        exit(1);
    }

    pid_t p1 = fork();
    if (p1 < 0) {
        perror("fork");
        exit(1);
    }
    if (p1 == 0) {
        /* grep "error" < log.txt  (stdout -> pipe) */
        int in = open("log.txt", O_RDONLY);
        if (in == -1) {
            perror("open log.txt");
            _exit(1);
        }
        dup2(in, STDIN_FILENO);
        dup2(fd[1], STDOUT_FILENO);
        close(in);
        close(fd[0]);
        close(fd[1]);
        execlp("grep", "grep", "error", (char *)NULL);
        perror("execlp grep");
        _exit(127);
    }

    pid_t p2 = fork();
    if (p2 < 0) {
        perror("fork");
        exit(1);
    }
    if (p2 == 0) {
        /* wc -l  (stdin <- pipe) */
        dup2(fd[0], STDIN_FILENO);
        close(fd[0]);
        close(fd[1]);
        execlp("wc", "wc", "-l", (char *)NULL);
        perror("execlp wc");
        _exit(127);
    }

    close(fd[0]);
    close(fd[1]);
    waitpid(p1, NULL, 0);
    waitpid(p2, NULL, 0);
    return 0;
}
