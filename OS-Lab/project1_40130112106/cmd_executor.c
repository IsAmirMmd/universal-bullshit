/*
 * cmd_executor.c - Simple Command Executor
 *
 * A tiny shell: reads a line, splits it into a command and arguments and
 * runs it. Built-ins (exit, pwd) run directly in the parent process;
 * every other command is run with fork() + execvp() + wait().
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#include <limits.h>
#include <unistd.h>
#include <sys/types.h>
#include <sys/wait.h>

#define MAX_LINE 1024   /* longest accepted input line         */
#define MAX_ARGS 64     /* command name + arguments (+ NULL)   */

#ifndef PATH_MAX
#define PATH_MAX 4096
#endif

/* Split `line` in place on blanks; fills argv (NULL-terminated), returns argc. */
static int parse_line(char *line, char *argv[])
{
    int argc = 0;
    char *token = strtok(line, " \t\r\n");

    while (token != NULL && argc < MAX_ARGS - 1) {
        argv[argc++] = token;
        token = strtok(NULL, " \t\r\n");
    }
    argv[argc] = NULL;
    return argc;
}

/* Built-in: pwd (uses getcwd, no fork). */
static void builtin_pwd(void)
{
    char cwd[PATH_MAX];

    if (getcwd(cwd, sizeof(cwd)) != NULL)
        printf("%s\n", cwd);
    else
        perror("pwd");
}

/* External command: fork + execvp + wait. */
static void run_external(char *argv[])
{
    pid_t pid = fork();

    if (pid < 0) {                       /* fork failed */
        fprintf(stderr, "fork failed\n");
        return;
    }

    if (pid == 0) {                      /* child: replace image with command */
        execvp(argv[0], argv);
        /* only reached if execvp failed */
        fprintf(stderr, "command not found: %s\n", argv[0]);
        _exit(127);
    }

    /* parent: wait for this child so it never stays a zombie */
    while (waitpid(pid, NULL, 0) == -1) {
        if (errno != EINTR)
            break;
    }
}

int main(void)
{
    char line[MAX_LINE];
    char *argv[MAX_ARGS];

    for (;;) {
        printf("cmd> ");
        fflush(stdout);

        if (fgets(line, sizeof(line), stdin) == NULL) {   /* EOF (Ctrl+D) */
            printf("\n");
            break;
        }

        /* line longer than the buffer: drop the rest of it */
        if (strchr(line, '\n') == NULL && !feof(stdin)) {
            int c;
            while ((c = getchar()) != '\n' && c != EOF)
                ;
        }

        if (parse_line(line, argv) == 0)                  /* empty line */
            continue;

        if (strcmp(argv[0], "exit") == 0)
            break;
        else if (strcmp(argv[0], "pwd") == 0)
            builtin_pwd();
        else
            run_external(argv);
    }

    return 0;
}
