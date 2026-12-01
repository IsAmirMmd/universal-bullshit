clear;
clc;
close all;
clear all;

%% Amir Mohammad Lotfipour - 40130112106

function [up, down, toward_zero] = round_directions(x)
    up          = ceil(x);   % toward +infinity
    down        = floor(x);  % toward -infinity
    toward_zero = fix(x);    % toward zero
end

x = input('Enter a decimal number: ');

[up, down, zero_dir] = round_directions(x);

fprintf('Round toward +inf : %d\n', up);
fprintf('Round toward -inf : %d\n', down);
fprintf('Round toward zero : %d\n', zero_dir);
